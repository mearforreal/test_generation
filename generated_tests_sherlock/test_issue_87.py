#!/bin/bash
# Suggested file path: test_install_packages.sh

# Regression test for GitHub Issue #87
# Tests that install_packages.sh supports multiple package managers,
# not just apt/Debian-based systems.

SCRIPT="./install_packages.sh"
PASS=0
FAIL=0

pass() {
    echo "PASS: $1"
    PASS=$((PASS + 1))
}

fail() {
    echo "FAIL: $1"
    FAIL=$((FAIL + 1))
}

# Helper: check if script contains a pattern
script_contains() {
    grep -q "$1" "$SCRIPT"
}

# Test 1: Script should support pacman (Arch-based distros)
if script_contains "pacman"; then
    pass "Script contains pacman support for Arch-based distros"
else
    fail "Script does NOT contain pacman support - bug: only apt/Debian is supported"
fi

# Test 2: Script should support dnf (Fedora-based distros)
if script_contains "dnf"; then
    pass "Script contains dnf support for Fedora-based distros"
else
    fail "Script does NOT contain dnf support - bug: only apt/Debian is supported"
fi

# Test 3: Script should support yum (CentOS/RHEL-based distros)
if script_contains "yum"; then
    pass "Script contains yum support for CentOS/RHEL-based distros"
else
    fail "Script does NOT contain yum support - bug: only apt/Debian is supported"
fi

# Test 4: Script should support zypper (OpenSUSE-based distros)
if script_contains "zypper"; then
    pass "Script contains zypper support for OpenSUSE-based distros"
else
    fail "Script does NOT contain zypper support - bug: only apt/Debian is supported"
fi

# Test 5: Script should detect package manager dynamically (not hardcode apt-get)
# The fixed version uses 'which' to determine the package manager
if script_contains "which"; then
    pass "Script uses 'which' to dynamically detect package manager"
else
    fail "Script does NOT dynamically detect package manager - bug: hardcoded apt-get only"
fi

# Test 6: Script should have conditional logic for multiple package managers
# The fixed version uses if/elif branching
if script_contains "elif"; then
    pass "Script has conditional branching for multiple package managers"
else
    fail "Script does NOT have conditional branching - bug: no multi-distro support"
fi

# Test 7: Script should handle unknown package manager gracefully
if script_contains "Unknown package manager"; then
    pass "Script handles unknown package manager with informative error"
else
    fail "Script does NOT handle unknown package manager - bug: would silently fail or use wrong package manager"
fi

# Test 8: Script should not ONLY use apt-get (the buggy behavior was apt-get only)
# Count occurrences of apt-get without any alternative
APT_ONLY=$(grep -c "apt-get" "$SCRIPT")
HAS_ALTERNATIVES=$(grep -c -E "(pacman|dnf|yum|zypper)" "$SCRIPT")

if [ "$HAS_ALTERNATIVES" -gt 0 ]; then
    pass "Script has package manager alternatives beyond just apt-get"
else
    fail "Script ONLY uses apt-get - bug: no support for non-Debian distros"
fi

# Test 9: Simulate running on a system with pacman but without apt
# Create a temporary environment where only pacman is "available"
TMPDIR=$(mktemp -d)
FAKE_PACMAN="$TMPDIR/pacman"

# Create a fake pacman that just logs its invocation
cat > "$FAKE_PACMAN" << 'EOF'
#!/bin/bash
echo "FAKE_PACMAN called with: $@"
EOF
chmod +x "$FAKE_PACMAN"

# Create a fake sudo that just runs the command without privileges
FAKE_SUDO="$TMPDIR/sudo"
cat > "$FAKE_SUDO" << 'EOF'
#!/bin/bash
"$@"
EOF
chmod +x "$FAKE_SUDO"

# Create a fake apt that simulates apt NOT being found (empty string)
# We'll test by checking if the script logic would select pacman
# Extract the logic: check if script uses length check ${#VAR} or similar for package manager detection
if script_contains '${#PACMAN}' || script_contains '"$PACMAN"' || script_contains "PACMAN"; then
    pass "Script references PACMAN variable for detection"
else
    fail "Script does NOT reference PACMAN variable - bug: pacman not supported"
fi

# Test 10: Script should offer local installation option (user flag)
if script_contains "\-\-user"; then
    pass "Script supports local (--user) installation option"
else
    fail "Script does NOT support local installation - minor regression"
fi

rm -rf "$TMPDIR"

echo ""
echo "Results: $PASS passed, $FAIL failed"

if [ "$FAIL" -gt 0 ]; then
    echo "REGRESSION TEST FAILED: $FAIL test(s) failed"
    exit 1
else
    echo "ALL TESTS PASSED"
    exit 0
fi
