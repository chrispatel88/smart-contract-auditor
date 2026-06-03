"""Reentrancy detector — Find external calls before state updates."""
import re

class ReentrancyDetector:
    def __init__(self):
        self.patterns = [
            # External call followed by state change
            r'\.call\{value:.*?\}\(.*?\).*?(?:balances|balance|state|_balances)\s*[\-+]?=',
            r'\.transfer\(.*?\).*?(?:balances|balance)\s*[\-+]?=',
            r'\.send\(.*?\).*?(?:balances|balance)\s*[\-+]?=',
        ]
    
    def analyze(self, source: str, filepath: str) -> list:
        findings = []
        lines = source.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for external calls
            if '.call{value:' in line or '.transfer(' in line or '.send(' in line:
                # Look ahead for state changes
                for j in range(i, min(i + 10, len(lines))):
                    if re.search(r'(?:balances|balance|_balances|state)\s*[\-+]?=', lines[j-1]):
                        findings.append({
                            "id": f"R-{len(findings)+1:02d}",
                            "severity": "critical",
                            "title": "Reentrancy vulnerability",
                            "description": "External call before state update",
                            "file": filepath,
                            "line": i,
                            "fix": "Use ReentrancyGuard or checks-effects-interactions pattern",
                        })
                        break
        
        return findings
