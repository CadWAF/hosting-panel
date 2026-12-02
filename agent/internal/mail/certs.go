package mail

import (
	"crypto/x509"
	"encoding/pem"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"

	"hostingpanel/agent/internal/store"
	"hostingpanel/agent/internal/tasks"
)

// leLive is where certbot keeps issued certificates (a variable so tests can point elsewhere).
var leLive = "/etc/letsencrypt/live"

var emailRe = regexp.MustCompile(`^[^@\s]+@[^@\s]+\.[^@\s]+$`)

const acmeWebroot = "/var/www/letsencrypt"

// Cert is the state of the Let's Encrypt certificate for one host the mail service itself serves.
// Only the hosts the Administrator configured (the mail host, the webmail host and the Panel host, read-only) are listed: the Panel
// never issues a certificate for a name that is not in use.
type Cert struct {
	Role     string     `json:"role"` // "mail" | "webmail" | "panel" (read-only)
	Host     string     `json:"host"`
	Present  bool       `json:"present"`
	NotAfter *time.Time `json:"not_after,omitempty"`
	DaysLeft int        `json:"days_left"`
	Serving  bool       `json:"serving"` // the host is actually served over HTTPS with this certificate
}

func (m *Manager) webmailHost() string {
	h := strings.TrimPrefix(strings.TrimPrefix(m.cfg.WebmailURL, "https://"), "http://")
	return strings.ToLower(strings.TrimRight(h, "/"))
}

func (m *Manager) certHost(role string) (string, error) {
	var h string
	switch role {
	case "mail":
		h = m.cfg.Hostname
	case "webmail":
		h = m.webmailHost()
	default:
		return "", fmt.Errorf("%w: unknown certificate role", ErrInvalid)
	}
	if h == "" || !hostRe.MatchString(h) {
		return "", fmt.Errorf("%w: the %s host is not configured", ErrInvalid, role)
	}
	return h, nil
}

func certExpiry(host string) (time.Time, bool) {
	b, err := os.ReadFile(filepath.Join(leLive, host, "cert.pem"))
	if err != nil {
		return time.Time{}, false
	}
	blk, _ := pem.Decode(b)
	if blk == nil {
		return time.Time{}, false
	}
	c, err := x509.ParseCertificate(blk.Bytes)
	if err != nil {
		return time.Time{}, false
	}
	return c.NotAfter, true
}

func hasCert(host string) bool {
	_, err := os.Stat(filepath.Join(leLive, host, "fullchain.pem"))
	return err == nil
}

// Certificates lists the certificates of the configured mail and webmail hosts, and (read-only) the Panel's own host.
func (m *Manager) Certificates(panelHost string) []Cert {
	m.mu.Lock()
	defer m.mu.Unlock()
	var out []Cert
	for _, role := range []string{"mail", "webmail", "panel"} {
		h, err := m.certHost(role)
		if role == "panel" {
			h, err = strings.ToLower(panelHost), nil
			if !hostRe.MatchString(h) {
				continue
			}
		}
		if err != nil {
			continue
		}
		c := Cert{Role: role, Host: h}
		if exp, ok := certExpiry(h); ok {
			c.Present, c.NotAfter = true, &exp
			c.DaysLeft = int(exp.Sub(m.now()).Hours() / 24)
			// the webmail vhost is ours: it serves HTTPS as soon as the certificate exists; the mail host is a Site
			c.Serving = true
		}
		out = append(out, c)
	}
	return out
}

// writeWebmailVhost rewrites the webmail vhost (HTTPS is added when the certificate exists).
func (m *Manager) writeWebmailVhost() error {
	return os.WriteFile("/etc/nginx/sites-available/hp-webmail.conf", []byte(m.webmailVhost(m.phpSocket())), 0o644)
}

// IssueCert gets (or renews) the certificate for one role as a Task and switches the host to HTTPS.
func (m *Manager) IssueCert(tm *tasks.Manager, role, email string) (store.Task, error) {
	m.mu.Lock()
	host, err := m.certHost(role)
	m.mu.Unlock()
	if err != nil {
		return store.Task{}, err
	}
	if email != "" && !emailRe.MatchString(email) {
		return store.Task{}, fmt.Errorf("%w: invalid email", ErrInvalid)
	}
	return tm.Start("mail.cert", "Issue certificate for "+host, func(l *tasks.Log) error {
		run := func(name string, args ...string) error { return m.run.RunW(l, name, args...) }
		if err := os.MkdirAll(acmeWebroot, 0o755); err != nil {
			return err
		}
		if role == "webmail" {
			// make sure the challenge location is served before asking the CA
			if err := m.writeWebmailVhost(); err != nil {
				return err
			}
			if err := run("nginx", "-t"); err != nil {
				return err
			}
			if err := run("systemctl", "reload", "nginx"); err != nil {
				return err
			}
		}
		args := []string{"certonly", "--webroot", "-w", acmeWebroot, "-d", host, "--non-interactive", "--agree-tos",
			"--cert-name", host, "--deploy-hook", "systemctl reload nginx postfix dovecot"}
		if email != "" {
			args = append(args, "--email", email)
		} else {
			args = append(args, "--register-unsafely-without-email")
		}
		if err := run("certbot", args...); err != nil {
			return fmt.Errorf("certificate was not issued (the name must point to this server and port 80 must reach it): %w", err)
		}
		if role == "webmail" {
			if err := m.writeWebmailVhost(); err != nil {
				return err
			}
			if err := run("nginx", "-t"); err != nil {
				return err
			}
			return run("systemctl", "reload", "nginx")
		}
		// Postfix and Dovecot read the mail host's certificate: point Dovecot at it and reload both
		if err := m.writeDovecotSSL(); err != nil {
			return err
		}
		_ = run("systemctl", "reload", "postfix")
		return run("systemctl", "reload", "dovecot")
	})
}

// dovecotCert/dovecotKey: the mail host's real certificate once it exists, the self-signed one before that.
func (m *Manager) dovecotCert() string {
	if m.cfg.Hostname != "" && hasCert(m.cfg.Hostname) {
		return filepath.Join(leLive, m.cfg.Hostname, "fullchain.pem")
	}
	return "/etc/ssl/certs/ssl-cert-snakeoil.pem"
}

func (m *Manager) dovecotKey() string {
	if m.cfg.Hostname != "" && hasCert(m.cfg.Hostname) {
		return filepath.Join(leLive, m.cfg.Hostname, "privkey.pem")
	}
	return "/etc/ssl/private/ssl-cert-snakeoil.key"
}

// writeDovecotSSL rewrites the Dovecot config file so it uses the current certificate.
func (m *Manager) writeDovecotSSL() error {
	const p = "/etc/dovecot/conf.d/99-hostingpanel.conf"
	b, err := os.ReadFile(p)
	if err != nil {
		return err
	}
	var out []string
	for _, ln := range strings.Split(string(b), "\n") {
		switch {
		case strings.HasPrefix(ln, "ssl_cert ="):
			ln = "ssl_cert = <" + m.dovecotCert()
		case strings.HasPrefix(ln, "ssl_key ="):
			ln = "ssl_key = <" + m.dovecotKey()
		}
		out = append(out, ln)
	}
	return os.WriteFile(p, []byte(strings.Join(out, "\n")), 0o644)
}
