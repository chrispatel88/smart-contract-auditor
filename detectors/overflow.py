"""Integer overflow detector — Find unchecked arithmetic operations."""
import re

class OverflowDetector:
    def __init__(self):
        self.dangerous_ops = [
            r'\+\s*(?!require|assert)',
            r'\-\s*(?!require|assert)',
            r'\*\s*(?!require|assert)',
        ]
    
    def analyze(self, source: str, filepath: str) -> list:
        findings = []
        lines = source.split('\n')
        
        # Check compiler version
        pragma_match = re.search(r'pragma\s+solidity\s+\^(\d+\.\d+)', source)
        if pragma_match:
            version = float(pragma_match.group(1))
            if version >= 0.8:
                return findings  # 0.8+ has built-in overflow checks
        
        for i, line in enumerate(lines, 1):
            # Skip comments
            stripped = line.strip()
            if stripped.startswith('//'):
                continue
            
            # Check for arithmetic operations
            if re.search(r'\buint\d*\b.*?[+\-*]', line):
                if 'unchecked' not in line and 'SafeMath' not in source:
                    findings.append({
                        "id": f"O-{len(findings)+1:02d}",
                        "severity": "high",
                        "title": "Potential integer overflow",
                        "description": "Arithmetic operation without overflow protection",
                        "file": filepath,
                        "line": i,
                        "fix": "Use SafeMath library or Solidity >=0.8.0",
                    })
        
        return findings
