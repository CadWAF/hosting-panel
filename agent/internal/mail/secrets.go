package mail

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"database/sql"
	"encoding/base64"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// The Administrator wants to read a mailbox password back from the Panel, so besides the bcrypt hash Dovecot
// checks, an AES-256-GCM encrypted copy is kept. The key lives in its own root-only file next to the database,
// so a copy of the database alone does not reveal passwords. Mailboxes created before this feature have no copy
// until their password is set again.

func (m *Manager) pwKey() ([]byte, error) {
	p := filepath.Join(m.cfg.StateDir, "pw.key")
	if b, err := os.ReadFile(p); err == nil && len(b) == 32 {
		return b, nil
	}
	k := make([]byte, 32)
	if _, err := rand.Read(k); err != nil {
		return nil, err
	}
	if err := os.WriteFile(p, k, 0o600); err != nil {
		return nil, err
	}
	return k, nil
}

func (m *Manager) sealPassword(pw string) (string, error) {
	k, err := m.pwKey()
	if err != nil {
		return "", err
	}
	blk, _ := aes.NewCipher(k)
	g, _ := cipher.NewGCM(blk)
	nonce := make([]byte, g.NonceSize())
	if _, err := rand.Read(nonce); err != nil {
		return "", err
	}
	return base64.StdEncoding.EncodeToString(g.Seal(nonce, nonce, []byte(pw), nil)), nil
}

func (m *Manager) openPassword(enc string) (string, error) {
	k, err := m.pwKey()
	if err != nil {
		return "", err
	}
	raw, err := base64.StdEncoding.DecodeString(enc)
	blk, _ := aes.NewCipher(k)
	g, _ := cipher.NewGCM(blk)
	if err != nil || len(raw) < g.NonceSize() {
		return "", errors.New("stored password is unreadable")
	}
	out, err := g.Open(nil, raw[:g.NonceSize()], raw[g.NonceSize():], nil)
	return string(out), err
}

// RevealPassword returns the stored password; ErrNotFound-wrapped "not stored" when the mailbox predates the feature.
func (m *Manager) RevealPassword(id int64) (string, error) {
	if _, err := m.mailbox(id); err != nil {
		return "", err
	}
	var enc sql.NullString
	if err := m.db.QueryRow(`SELECT password_enc FROM mailboxes WHERE id=?`, id).Scan(&enc); err != nil {
		return "", err
	}
	if !enc.Valid || enc.String == "" {
		return "", fmt.Errorf("%w: the password of this mailbox is not stored (it was created before this feature) — set a new one", ErrInvalid)
	}
	return m.openPassword(enc.String)
}

// Connection is what a mail client needs to use one mailbox.
type Connection struct {
	Username string `json:"username"`
	Host     string `json:"host"`
	IMAPPort int    `json:"imap_port"`
	IMAPSec  string `json:"imap_security"`
	IMAPAlt  string `json:"imap_alt"`
	SMTPPort int    `json:"smtp_port"`
	SMTPSec  string `json:"smtp_security"`
	Webmail  string `json:"webmail"`
	POP3     bool   `json:"pop3"`
}

func (m *Manager) Connection(id int64) (Connection, error) {
	x, err := m.mailbox(id)
	if err != nil {
		return Connection{}, err
	}
	if m.cfg.Hostname == "" {
		return Connection{}, fmt.Errorf("%w: set the mail hostname first", ErrInvalid)
	}
	return Connection{Username: x.Email, Host: m.cfg.Hostname,
		IMAPPort: 993, IMAPSec: "SSL/TLS", IMAPAlt: "143 STARTTLS",
		SMTPPort: 587, SMTPSec: "STARTTLS",
		Webmail: strings.TrimRight(m.cfg.WebmailURL, "/")}, nil
}
