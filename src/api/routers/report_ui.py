"""Rapor goruntuleyici HTML arayuzu."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

REPORT_HTML = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ERPO - AI Rapor Paneli</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            min-height: 100vh;
        }
        .header {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border-bottom: 1px solid #334155;
            padding: 20px 40px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .header h1 {
            font-size: 24px;
            color: #38bdf8;
        }
        .header .subtitle {
            color: #94a3b8;
            font-size: 14px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 30px 40px;
        }
        .btn-group {
            display: flex;
            gap: 12px;
            margin-bottom: 30px;
            flex-wrap: wrap;
        }
        .btn {
            padding: 12px 24px;
            border: 1px solid #334155;
            background: #1e293b;
            color: #e2e8f0;
            border-radius: 8px;
            cursor: pointer;
            font-size: 15px;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .btn:hover {
            background: #334155;
            border-color: #38bdf8;
            color: #38bdf8;
        }
        .btn.active {
            background: #0ea5e9;
            border-color: #0ea5e9;
            color: white;
        }
        .btn.loading {
            opacity: 0.6;
            cursor: wait;
        }
        .report-card {
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 40px;
            min-height: 400px;
        }
        .report-card.empty {
            display: flex;
            align-items: center;
            justify-content: center;
            color: #64748b;
            font-size: 18px;
        }
        .report-content h1 {
            font-size: 26px;
            color: #38bdf8;
            margin-bottom: 24px;
            padding-bottom: 12px;
            border-bottom: 2px solid #334155;
        }
        .report-content h2 {
            font-size: 20px;
            color: #7dd3fc;
            margin-top: 28px;
            margin-bottom: 14px;
        }
        .report-content p {
            line-height: 1.8;
            margin-bottom: 14px;
            color: #cbd5e1;
            font-size: 15px;
        }
        .report-content ul, .report-content ol {
            margin-left: 24px;
            margin-bottom: 14px;
        }
        .report-content li {
            line-height: 1.8;
            margin-bottom: 6px;
            color: #cbd5e1;
        }
        .report-content strong {
            color: #f1f5f9;
        }
        .meta-bar {
            display: flex;
            gap: 20px;
            margin-top: 30px;
            padding-top: 16px;
            border-top: 1px solid #334155;
            color: #64748b;
            font-size: 13px;
        }
        .meta-bar span {
            display: flex;
            align-items: center;
            gap: 4px;
        }
        .spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 2px solid #334155;
            border-top: 2px solid #38bdf8;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        .error {
            background: #450a0a;
            border: 1px solid #dc2626;
            border-radius: 8px;
            padding: 16px;
            color: #fca5a5;
        }
        .kpi-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 30px;
        }
        .kpi-card {
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
        }
        .kpi-card .value {
            font-size: 28px;
            font-weight: bold;
            color: #38bdf8;
        }
        .kpi-card .label {
            font-size: 13px;
            color: #94a3b8;
            margin-top: 4px;
        }
    </style>
</head>
<body>
    <div class="header">
        <div>
            <h1>ERPO Intelligence Platform</h1>
            <div class="subtitle">AI-Powered ERP Analitik Raporlari</div>
        </div>
        <div id="status" style="color: #22c55e; font-size: 14px;">API Baglanti bekleniyor...</div>
    </div>

    <div class="container">
        <div class="kpi-row" id="kpis"></div>

        <div class="btn-group">
            <button class="btn" onclick="generateReport('daily-report')">
                Gunluk Rapor
            </button>
            <button class="btn" onclick="generateReport('anomaly-report')">
                Anomali Raporu
            </button>
            <button class="btn" onclick="generateReport('forecast-report')">
                Tahmin Raporu
            </button>
        </div>

        <div class="report-card empty" id="report-area">
            Rapor olusturmak icin yukaridaki butonlardan birini tiklayin
        </div>
    </div>

    <script>
        const API = 'http://127.0.0.1:8000/api/v1';

        // Sayfa yuklenince KPI'lari ve durumu kontrol et
        window.addEventListener('load', async () => {
            try {
                const res = await fetch(API + '/health');
                const data = await res.json();
                document.getElementById('status').textContent = 'API: ' + data.status;
                document.getElementById('status').style.color = '#22c55e';
                loadKPIs();
            } catch(e) {
                document.getElementById('status').textContent = 'API baglanti hatasi';
                document.getElementById('status').style.color = '#ef4444';
            }
        });

        async function loadKPIs() {
            try {
                const res = await fetch(API + '/dashboard/kpi-summary');
                const data = await res.json();
                const kpis = document.getElementById('kpis');
                kpis.innerHTML = `
                    <div class="kpi-card">
                        <div class="value">${formatMoney(data.total_revenue)}</div>
                        <div class="label">Toplam Gelir</div>
                    </div>
                    <div class="kpi-card">
                        <div class="value">${data.total_orders?.toLocaleString('tr-TR') || '-'}</div>
                        <div class="label">Siparis Sayisi</div>
                    </div>
                    <div class="kpi-card">
                        <div class="value">${data.active_customers || '-'}</div>
                        <div class="label">Aktif Musteri</div>
                    </div>
                    <div class="kpi-card">
                        <div class="value">${data.anomaly_count || '0'}</div>
                        <div class="label">Anomali</div>
                    </div>
                `;
            } catch(e) {
                console.log('KPI yuklenemedi:', e);
            }
        }

        function formatMoney(val) {
            if (!val) return '-';
            if (val >= 1e9) return (val / 1e9).toFixed(1) + ' Milyar';
            if (val >= 1e6) return (val / 1e6).toFixed(1) + 'M';
            if (val >= 1e3) return (val / 1e3).toFixed(0) + 'K';
            return val.toFixed(0);
        }

        async function generateReport(type) {
            const area = document.getElementById('report-area');
            area.className = 'report-card';
            area.innerHTML = '<div style="text-align:center;padding:60px"><div class="spinner"></div><br><br>AI rapor uretiliyor... (5-10 saniye)</div>';

            // Buton durumu
            document.querySelectorAll('.btn').forEach(b => {
                b.classList.remove('active');
                b.classList.add('loading');
            });
            event.target.closest('.btn').classList.add('active');

            try {
                const res = await fetch(API + '/narrative/' + type, { method: 'POST' });
                const data = await res.json();

                if (data.content) {
                    area.innerHTML = `
                        <div class="report-content">
                            ${markdownToHtml(data.content)}
                        </div>
                        <div class="meta-bar">
                            <span>Model: ${data.model_used || '-'}</span>
                            <span>Token: ${data.tokens_used || '-'}</span>
                            <span>Tarih: ${new Date().toLocaleDateString('tr-TR')}</span>
                        </div>
                    `;
                } else if (data.detail) {
                    area.innerHTML = '<div class="error">' + data.detail + '</div>';
                }
            } catch(e) {
                area.innerHTML = '<div class="error">Rapor uretilemedi: ' + e.message + '</div>';
            }

            document.querySelectorAll('.btn').forEach(b => b.classList.remove('loading'));
        }

        function markdownToHtml(md) {
            return md
                .replace(/^### (.+)$/gm, '<h3>$1</h3>')
                .replace(/^## (.+)$/gm, '<h2>$1</h2>')
                .replace(/^# (.+)$/gm, '<h1>$1</h1>')
                .replace(/\\*\\*(.+?)\\*\\*/g, '<strong>$1</strong>')
                .replace(/^- (.+)$/gm, '<li>$1</li>')
                .replace(/(<li>.*<\\/li>)/s, '<ul>$1</ul>')
                .replace(/\\n\\n/g, '</p><p>')
                .replace(/\\n/g, '<br>')
                .replace(/^(?!<[hul])/gm, function(match) {
                    return match ? '<p>' + match : match;
                });
        }
    </script>
</body>
</html>
"""


@router.get("/reports", response_class=HTMLResponse)
async def report_viewer():
    """AI rapor goruntuleyici arayuzu."""
    return REPORT_HTML
