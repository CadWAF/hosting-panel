package system

import (
	"fmt"
	"net/netip"
	"strings"
)

// MaxAllowIPs caps one allow list.
const MaxAllowIPs = 200

// NormalizeIPs validates addresses and CIDR ranges and returns them in canonical form without duplicates.
// The result is safe to write into an nginx allow directive.
func NormalizeIPs(in []string) ([]string, error) {
	if len(in) > MaxAllowIPs {
		return nil, fmt.Errorf("at most %d addresses", MaxAllowIPs)
	}
	seen := map[string]bool{}
	out := []string{}
	for _, raw := range in {
		v := strings.TrimSpace(raw)
		var c string
		if strings.Contains(v, "/") {
			p, err := netip.ParsePrefix(v)
			if err != nil {
				return nil, fmt.Errorf("%q is not a valid address range", raw)
			}
			c = p.Masked().String()
		} else {
			a, err := netip.ParseAddr(v)
			if err != nil || a.Zone() != "" {
				return nil, fmt.Errorf("%q is not a valid IP address", raw)
			}
			c = a.Unmap().String()
		}
		if !seen[c] {
			seen[c] = true
			out = append(out, c)
		}
	}
	return out, nil
}
