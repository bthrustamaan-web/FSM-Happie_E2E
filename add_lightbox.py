import re
from pathlib import Path

def enhance_report_with_lightbox(report_path: Path):
    if not report_path.exists():
        return
    text = report_path.read_text(encoding="utf-8")
    if "openModal" in text:
        return

    modal_css = """
        .screenshot-card .img-wrapper {
            position: relative;
            cursor: pointer;
            border-radius: 8px;
            overflow: hidden;
            display: block;
        }
        .screenshot-card .img-overlay {
            position: absolute;
            inset: 0;
            background: rgba(15, 23, 42, 0.65);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            font-size: 14px;
            font-weight: 600;
            opacity: 0;
            transition: opacity 0.2s ease;
        }
        .screenshot-card .img-wrapper:hover .img-overlay {
            opacity: 1;
        }
        .modal {
            display: none;
            position: fixed;
            z-index: 999999;
            left: 0;
            top: 0;
            width: 100vw;
            height: 100vh;
            background-color: rgba(11, 17, 32, 0.94);
            backdrop-filter: blur(8px);
            align-items: center;
            justify-content: center;
            flex-direction: column;
            padding: 20px;
        }
        .modal-content {
            max-width: 95%;
            max-height: 88vh;
            border-radius: 8px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.9);
            border: 1px solid #475569;
            object-fit: contain;
        }
        .modal-title {
            color: #f8fafc;
            font-size: 16px;
            margin-bottom: 12px;
            font-weight: 600;
            letter-spacing: 0.5px;
        }
        .modal-close {
            position: absolute;
            top: 20px;
            right: 32px;
            color: #f8fafc;
            font-size: 36px;
            font-weight: bold;
            cursor: pointer;
            transition: color 0.2s;
        }
        .modal-close:hover {
            color: #38bdf8;
        }
    """
    text = text.replace("</style>", modal_css + "\n    </style>")

    def repl(m):
        card_title = m.group(1)
        b64 = m.group(2)
        alt = m.group(3)
        return (
            f'<div class="card-title">{card_title}</div>\n'
            f'<div class="img-wrapper" onclick="openModal(\'{b64}\', \'{card_title}\')" title="🔍 Click to view full-resolution enlarged photo">\n'
            f'    <img src="{b64}" alt="{alt}" />\n'
            f'    <div class="img-overlay"><span>🔍 Click to Enlarge</span></div>\n'
            f'</div>'
        )

    text = re.sub(
        r'<div class="card-title">(.*?)</div>\s*<a href="([^"]+)" target="_blank">\s*<img src="[^"]+" alt="([^"]*)"\s*/>\s*</a>',
        repl,
        text
    )

    modal_html = """
    <!-- Lightbox Modal -->
    <div id="imgModal" class="modal" onclick="closeModal()">
        <span class="modal-close" onclick="closeModal()">&times;</span>
        <div class="modal-title" id="modalTitle"></div>
        <img class="modal-content" id="modalImg" alt="Enlarged screenshot" />
    </div>

    <script>
        function openModal(src, title) {
            const modal = document.getElementById('imgModal');
            const modalImg = document.getElementById('modalImg');
            const modalTitle = document.getElementById('modalTitle');
            modal.style.display = 'flex';
            modalImg.src = src;
            modalTitle.innerText = title;
        }
        function closeModal() {
            document.getElementById('imgModal').style.display = 'none';
        }
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') closeModal();
        });
    </script>
    </body>
    """
    text = text.replace("</body>", modal_html)
    report_path.write_text(text, encoding="utf-8")
    print(f"Enhanced {report_path.name} with Click-to-Enlarge Lightbox!")

if __name__ == "__main__":
    for report in Path("reports").glob("*crud_report.html"):
        enhance_report_with_lightbox(report)
