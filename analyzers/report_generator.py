"""Report generator — Generate audit reports in various formats."""
import json
from jinja2 import Template

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Smart Contract Audit Report</title>
    <style>
        body { font-family: monospace; background: #1a1a2e; color: #e0e0e0; padding: 20px; }
        h1 { color: #00d4ff; }
        .critical { color: #ff4444; }
        .high { color: #ff8800; }
        .medium { color: #ffcc00; }
        .low { color: #4488ff; }
        .info { color: #888888; }
        .finding { background: #16213e; padding: 10px; margin: 5px 0; border-radius: 4px; }
        code { background: #0d1117; padding: 2px 4px; }
    </style>
</head>
<body>
    <h1>🔐 Smart Contract Audit Report</h1>
    {% for result in results %}
    <h2>{{ result.file }}</h2>
    <p>Total findings: {{ result.total }}</p>
    {% for f in result.findings %}
    <div class="finding {{ f.severity }}">
        <strong>[{{ f.id }}] {{ f.title }}</strong>
        <p>{{ f.description }}</p>
        <p>Line: {{ f.line }}</p>
        <p>Fix: {{ f.fix }}</p>
    </div>
    {% endfor %}
    {% endfor %}
</body>
</html>
"""

class ReportGenerator:
    def generate(self, results: list, output_path: str, format: str = "text"):
        if format == "json":
            with open(output_path, "w") as f:
                json.dump(results, f, indent=2)
        elif format == "html":
            template = Template(HTML_TEMPLATE)
            html = template.render(results=results)
            with open(output_path, "w") as f:
                f.write(html)
        else:
            with open(output_path, "w") as f:
                for result in results:
                    f.write(f"\n{'='*60}\n")
                    f.write(f"File: {result['file']}\n")
                    f.write(f"Findings: {result['total']}\n")
                    for finding in result['findings']:
                        f.write(f"\n[{finding['id']}] {finding['title']}\n")
                        f.write(f"  Severity: {finding['severity']}\n")
                        f.write(f"  Line: {finding.get('line', 'N/A')}\n")
                        f.write(f"  Fix: {finding['fix']}\n")
