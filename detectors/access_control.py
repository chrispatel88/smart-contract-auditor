"""Access control detector — Find missing modifiers and tx.origin abuse."""
import re

class AccessControlDetector:
    def analyze(self, source: str, filepath: str) -> list:
        findings = []
        lines = source.split('\n')
        
        # Check for tx.origin
        for i, line in enumerate(lines, 1):
            if 'tx.origin' in line and 'require' in line:
                findings.append({
                    "id": f"A-{len(findings)+1:02d}",
                    "severity": "high",
                    "title": "tx.origin authentication",
                    "description": "Using tx.origin for authentication is vulnerable to phishing",
                    "file": filepath,
                    "line": i,
                    "fix": "Use msg.sender instead of tx.origin",
                })
        
        # Check for missing access control on critical functions
        critical_fns = ['withdraw', 'transfer', 'approve', 'mint', 'burn', 'pause', 'unpause']
        for i, line in enumerate(lines, 1):
            for fn in critical_fns:
                if f'function {fn}' in line:
                    # Check if modifier present
                    if 'onlyOwner' not in line and 'onlyRole' not in line and 'require' not in lines[min(i, len(lines)-1)]:
                        findings.append({
                            "id": f"A-{len(findings)+1:02d}",
                            "severity": "high",
                            "title": f"Missing access control on {fn}()",
                            "description": f"Function {fn} has no access control modifier",
                            "file": filepath,
                            "line": i,
                            "fix": f"Add onlyOwner or appropriate role-based access control",
                        })
        
        return findings
