#!/usr/bin/env python3
"""
Smart Contract Auditor — Main entry point.
Runs static analysis, AI detection, and generates audit report.
"""
import argparse
import os
import json
from pathlib import Path
from detectors.reentrancy import ReentrancyDetector
from detectors.overflow import OverflowDetector
from detectors.access_control import AccessControlDetector
from detectors.gas_optimization import GasDetector
from analyzers.report_generator import ReportGenerator
from analyzers.ai_analyzer import AIAnalyzer

class AuditEngine:
    def __init__(self, use_ai: bool = False, confidence: float = 0.7):
        self.detectors = [
            ReentrancyDetector(),
            OverflowDetector(),
            AccessControlDetector(),
            GasDetector(),
        ]
        self.ai = AIAnalyzer() if use_ai else None
        self.confidence = confidence
    
    def audit_file(self, filepath: str) -> dict:
        with open(filepath) as f:
            source = f.read()
        
        findings = []
        for detector in self.detectors:
            results = detector.analyze(source, filepath)
            findings.extend(results)
        
        if self.ai:
            ai_findings = self.ai.analyze(source, filepath)
            findings.extend([f for f in ai_findings if f["confidence"] >= self.confidence])
        
        return {
            "file": filepath,
            "findings": sorted(findings, key=lambda x: self._severity_order(x["severity"])),
            "total": len(findings),
        }
    
    def audit_directory(self, dirpath: str, recursive: bool = True) -> list:
        results = []
        pattern = "**/*.sol" if recursive else "*.sol"
        for sol_file in Path(dirpath).glob(pattern):
            results.append(self.audit_file(str(sol_file)))
        return results
    
    def _severity_order(self, severity: str) -> int:
        order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        return order.get(severity.lower(), 5)

def main():
    parser = argparse.ArgumentParser(description="Smart Contract Auditor")
    parser.add_argument("--file", type=str, help="Single file to audit")
    parser.add_argument("--dir", type=str, help="Directory to audit")
    parser.add_argument("--recursive", action="store_true", default=True)
    parser.add_argument("--output", type=str, default=None)
    parser.add_argument("--format", choices=["text", "json", "html", "pdf"], default="text")
    parser.add_argument("--ai", action="store_true", help="Enable AI analysis")
    parser.add_argument("--confidence", type=float, default=0.7)
    args = parser.parse_args()
    
    if not args.file and not args.dir:
        parser.error("Must specify --file or --dir")
    
    engine = AuditEngine(use_ai=args.ai, confidence=args.confidence)
    
    print(f"\n{'='*60}")
    print(f"  Smart Contract Auditor")
    print(f"  AI: {'enabled' if args.ai else 'disabled'}")
    print(f"{'='*60}\n")
    
    if args.file:
        result = engine.audit_file(args.file)
        results = [result]
    else:
        results = engine.audit_directory(args.dir, args.recursive)
    
    # Print findings
    total_findings = 0
    for result in results:
        print(f"\n📄 {result['file']}")
        print(f"   Findings: {result['total']}")
        total_findings += result['total']
        
        for f in result['findings']:
            icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵", "info": "ℹ️"}.get(f["severity"], "❓")
            print(f"   {icon} [{f['id']}] {f['title']} (line {f.get('line', '?')})")
    
    print(f"\n{'='*60}")
    print(f"  Total findings: {total_findings}")
    print(f"{'='*60}")
    
    # Generate report
    if args.output:
        report_gen = ReportGenerator()
        report_gen.generate(results, args.output, args.format)
        print(f"\n✅ Report saved to {args.output}")

if __name__ == "__main__":
    main()
