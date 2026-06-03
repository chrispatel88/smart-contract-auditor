"""Gas optimization detector — Find gas-inefficient patterns."""
import re

class GasDetector:
    def analyze(self, source: str, filepath: str) -> list:
        findings = []
        lines = source.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Storage in loops
            if re.search(r'for\s*\(.*?\)', line):
                for j in range(i, min(i + 20, len(lines))):
                    if 'SSTORE' in lines[j-1] or re.search(r'\w+\s*=\s*', lines[j-1]):
                        findings.append({
                            "id": f"G-{len(findings)+1:02d}",
                            "severity": "info",
                            "title": "Storage write in loop",
                            "description": "Consider caching storage variable in memory",
                            "file": filepath,
                            "line": j,
                            "fix": "Cache storage variable in memory before loop",
                        })
                        break
            
            # String concatenation
            if 'string(' in line and '+' in line:
                findings.append({
                    "id": f"G-{len(findings)+1:02d}",
                    "severity": "info",
                    "title": "String concatenation",
                    "description": "Use bytes.concat() or abi.encodePacked() instead",
                    "file": filepath,
                    "line": i,
                    "fix": "Replace string concatenation with bytes.concat()",
                })
        
        return findings
