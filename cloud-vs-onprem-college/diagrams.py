"""Draws the two architecture diagrams with matplotlib."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def _box(ax, x, y, w, h, text, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008",
                                fc=fc, ec="#333333", lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)


def _arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=1.6, color="#333333"))


def _draw(title, columns, bottom, color, path):
    fig, ax = plt.subplots(figsize=(13, 6.8))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title(title, fontsize=14, fontweight="bold")
    w, gap = 0.16, 0.04
    for i, (header, items) in enumerate(columns):
        x = 0.02 + i * (w + gap)
        ax.text(x + w / 2, 0.93, header, ha="center", fontsize=10.5, fontweight="bold")
        for j, item in enumerate(items):
            _box(ax, x, 0.78 - j * 0.13, w, 0.10, item, color)
        if i < len(columns) - 1:
            _arrow(ax, x + w + 0.003, 0.55, x + w + gap - 0.003, 0.55)
    bw = 0.96 / len(bottom) - 0.02
    for k, text in enumerate(bottom):
        _box(ax, 0.02 + k * (bw + 0.02), 0.04, bw, 0.10, text, "#EEEEEE")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def draw_all(out="diagrams"):
    _draw("Cloud Architecture (AWS-style) - College Data System",
          [("1. Sources", ["Student Info System", "Attendance App", "Exam Portal", "LMS / E-learning", "Library System"]),
           ("2. Ingestion", ["API Gateway", "AWS Glue (ETL jobs)", "Kinesis (optional stream)"]),
           ("3. Storage", ["S3 Data Lake (raw)", "S3 Curated (Parquet)", "RDS / Redshift"]),
           ("4. Processing", ["Athena (SQL)", "EC2 / Lambda (Python)", "Lake Formation (catalog)"]),
           ("5. Output", ["QuickSight Dashboard", "Reports / CSV export", "Alerts (SNS)"])],
          ["Security: IAM + VPC + KMS", "Backup: S3 versioning + Glacier", "Monitoring: CloudWatch + Cost Explorer"],
          "#CFE8FF", f"{out}/cloud_architecture.png")
    _draw("On-Premises Architecture - College Data System",
          [("1. Sources", ["Student Info System", "Attendance App", "Exam Portal", "LMS / E-learning", "Library System"]),
           ("2. Ingestion", ["Campus LAN / Switch", "ETL Server (Python + cron)"]),
           ("3. Storage", ["File Server / NAS", "SAN (RAID storage)", "PostgreSQL / MySQL DB"]),
           ("4. Processing", ["Application Servers", "Python / Pandas batch jobs"]),
           ("5. Output", ["Local BI Dashboard", "Reports / CSV export", "Email alerts"])],
          ["Security: Firewall + VLAN + AD login", "Backup: tape + secondary DR room", "Monitoring: Nagios / Zabbix + UPS"],
          "#FFE3C2", f"{out}/onprem_architecture.png")
