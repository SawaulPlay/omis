from flask import Flask, jsonify, request, render_template_string
from ad_analytics_system import (
    AdvertisingAnalyticsSystem,
    User, UserRole,
    Campaign, CampaignStatus, ChannelType,
)

app = Flask(__name__)

# ---------------- ИНИЦИАЛИЗАЦИЯ СИСТЕМЫ ----------------

system = AdvertisingAnalyticsSystem()

default_user = User(
    id="u_web",
    name="Web UI User",
    role=UserRole.MARKETER,
    email="webui@example.com",
)
system.data_store.store_user(default_user)


def init_demo_data():
    if system.data_store.get_all_campaigns():
        return

    demo_campaigns = [
        ("c1", "Google Ads Q4 2024", ChannelType.GOOGLE_ADS, 10000, CampaignStatus.ACTIVE),
        ("c2", "Facebook Fall Campaign", ChannelType.FACEBOOK, 6000, CampaignStatus.ACTIVE),
        ("c3", "Yandex Winter Promo", ChannelType.YANDEX, 4000, CampaignStatus.ACTIVE),
        ("c4", "Instagram Spring", ChannelType.INSTAGRAM, 5500, CampaignStatus.DRAFT),
    ]

    for cid, name, channel, budget, status in demo_campaigns:
        camp = Campaign(
            id=cid,
            name=name,
            channel=channel,
            budget=budget,
            status=status,
            created_by=default_user,
        )
        system.data_collection.collect_campaign_data(camp)
        system.data_store.store_campaign(camp)


init_demo_data()

# ---------------- HTML UI ----------------

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Система анализа рекламных кампаний</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            margin: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background: linear-gradient(135deg, #5b3cc4, #5865f2);
            min-height: 100vh;
            color: #1f2933;
        }
        .app-container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 24px 16px 48px;
        }
        .card {
            background: #ffffff;
            border-radius: 16px;
            box-shadow: 0 22px 45px rgba(15, 23, 42, 0.25);
            padding: 24px 28px;
            margin-bottom: 24px;
        }
        .app-header-title {
            font-size: 28px;
            font-weight: 700;
            color: #1f2933;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .tabs {
            display: flex;
            gap: 16px;
            border-bottom: 2px solid rgba(148, 163, 184, 0.3);
            margin-bottom: 0;
            background: transparent;
        }
        .tab-btn {
            position: relative;
            padding: 14px 22px;
            border: none;
            background: transparent;
            font-size: 15px;
            font-weight: 600;
            color: #6b7280;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .tab-btn.active {
            color: #2563eb;
        }
        .tab-btn.active::after {
            content: "";
            position: absolute;
            left: 0;
            right: 0;
            bottom: -2px;
            height: 3px;
            border-radius: 999px 999px 0 0;
            background: linear-gradient(to right, #4f46e5, #22c55e);
        }
        .tab-content {
            display: none;
            margin-top: 0;
        }
        .tab-content.active {
            display: block;
        }
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 16px;
        }
        .kpi-card {
            background: #f9fafb;
            border-radius: 14px;
            padding: 14px 16px;
            border: 1px solid rgba(148, 163, 184, 0.3);
        }
        .kpi-label {
            font-size: 13px;
            font-weight: 600;
            color: #6b7280;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .kpi-value {
            margin-top: 6px;
            font-size: 22px;
            font-weight: 700;
            color: #111827;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }
        th, td {
            padding: 10px 12px;
            border-bottom: 1px solid #e5e7eb;
            text-align: left;
        }
        th {
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #6b7280;
            background: #f9fafb;
        }
        tbody tr:hover {
            background: #f3f4ff;
        }
        .btn {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 10px 16px;
            border-radius: 999px;
            border: none;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            background: linear-gradient(135deg, #4f46e5, #22c55e);
            color: white;
            box-shadow: 0 12px 20px rgba(37, 99, 235, 0.45);
        }
        .btn-secondary {
            background: #e5e7eb;
            color: #111827;
            box-shadow: none;
        }
        .form-group {
            margin-bottom: 16px;
        }
        .form-label {
            font-size: 14px;
            font-weight: 600;
            color: #4b5563;
            margin-bottom: 6px;
            display: block;
        }
        input[type="text"], input[type="number"], select {
            width: 100%;
            padding: 10px 12px;
            border-radius: 10px;
            border: 1px solid #d1d5db;
            font-size: 14px;
            outline: none;
            box-sizing: border-box;
        }
        input:focus, select:focus {
            border-color: #4f46e5;
            box-shadow: 0 0 0 1px rgba(79, 70, 229, 0.25);
        }
        .alert {
            padding: 10px 12px;
            border-radius: 10px;
            font-size: 14px;
            margin-bottom: 12px;
        }
        .alert-error {
            background: #fee2e2;
            color: #b91c1c;
        }
        .alert-success {
            background: #dcfce7;
            color: #166534;
        }
        @media (max-width: 900px) {
            .kpi-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
        @media (max-width: 640px) {
            .kpi-grid {
                grid-template-columns: 1fr;
            }
            .tabs {
                overflow-x: auto;
            }
        }
    </style>
</head>
<body>
<div class="app-container">
    <div class="card" style="margin-bottom: 16px;">
        <div class="app-header-title">
            <span style="font-size: 26px;">📊</span>
            <div>
                <div>Система анализа рекламных кампаний</div>
                <div style="font-size: 13px; color: #6b7280; margin-top: 2px;">
                    Полное управление кампаниями, анализ и рекомендации прямо в браузере
                </div>
            </div>
        </div>
    </div>

    <div class="card" style="padding-bottom: 0;">
        <div class="tabs">
            <button class="tab-btn active" data-tab="dashboard">📋 Дашборд</button>
            <button class="tab-btn" data-tab="campaigns">🎯 Кампании</button>
            <button class="tab-btn" data-tab="create">➕ Создать</button>
            <button class="tab-btn" data-tab="analysis">🔍 Анализ</button>
            <button class="tab-btn" data-tab="recommendations">💡 Рекомендации</button>
        </div>
    </div>

    <!-- Дашборд -->
    <div class="card tab-content active" id="tab-dashboard">
        <h2 style="margin-top: 0; margin-bottom: 8px;">Дашборд</h2>
        <p style="margin-top: 0; margin-bottom: 18px; color: #6b7280;">
            Основные показатели вашей рекламной деятельности
        </p>
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">РАСХОДЫ</div>
                <div class="kpi-value" id="kpi-spend">-</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">ДОХОД</div>
                <div class="kpi-value" id="kpi-revenue">-</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">ROI</div>
                <div class="kpi-value" id="kpi-roi">-</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">КАМПАНИИ</div>
                <div class="kpi-value" id="kpi-campaigns">-</div>
            </div>
        </div>

        <h3 style="margin-top: 24px; margin-bottom: 10px;">📊 ROI по каналам</h3>
        <table>
            <thead>
            <tr>
                <th>Канал</th>
                <th>ROI</th>
            </tr>
            </thead>
            <tbody id="channel-roi-body">
            <tr><td colspan="2">Загрузка...</td></tr>
            </tbody>
        </table>
    </div>

    <!-- Кампании -->
    <div class="card tab-content" id="tab-campaigns">
        <h2 style="margin-top: 0; margin-bottom: 8px;">Все кампании</h2>
        <p style="margin-top: 0; margin-bottom: 12px; color: #6b7280;">
            Полный список вашей рекламной деятельности
        </p>
        <div id="campaigns-alert" class="alert alert-error" style="display:none;"></div>
        <div style="margin-bottom: 12px;">
            <button class="btn btn-secondary" onclick="loadCampaigns()">🔄 Обновить</button>
        </div>
        <table>
            <thead>
            <tr>
                <th>Название</th>
                <th>Канал</th>
                <th>Бюджет</th>
                <th>Статус</th>
                <th>Impressions</th>
                <th>Clicks</th>
                <th>Conversions</th>
                <th>ROI</th>
            </tr>
            </thead>
            <tbody id="campaigns-body">
            <tr><td colspan="8">Загрузка...</td></tr>
            </tbody>
        </table>
    </div>

    <!-- Создать -->
    <div class="card tab-content" id="tab-create">
        <h2 style="margin-top: 0; margin-bottom: 8px;">Создать новую кампанию</h2>
        <p style="margin-top: 0; margin-bottom: 12px; color: #6b7280;">
            Добавьте новую рекламную кампанию в систему
        </p>
        <div id="create-alert" class="alert" style="display:none;"></div>

        <div class="form-group">
            <label class="form-label">Название кампании</label>
            <input type="text" id="create-name" placeholder="Например: Весенняя распродажа">
        </div>
        <div class="form-group">
            <label class="form-label">Рекламный канал</label>
            <select id="create-channel">
                <option value="google_ads">Google Ads</option>
                <option value="facebook">Facebook</option>
                <option value="instagram">Instagram</option>
                <option value="yandex">Yandex</option>
                <option value="vk">VK</option>
                <option value="email">Email</option>
            </select>
        </div>
        <div class="form-group">
            <label class="form-label">Бюджет ($)</label>
            <input type="number" id="create-budget" min="0" step="1" value="1000">
        </div>
        <button class="btn" onclick="createCampaign()">✅ Создать кампанию</button>
    </div>

    <!-- Анализ -->
    <div class="card tab-content" id="tab-analysis">
        <h2 style="margin-top: 0; margin-bottom: 8px;">Анализ метрик</h2>
        <p style="margin-top: 0; margin-bottom: 12px; color: #6b7280;">
            Детальный анализ производительности кампаний
        </p>
        <div class="form-group">
            <label class="form-label">Выберите кампанию</label>
            <select id="analysis-campaign" onchange="loadCampaignMetrics()">
            </select>
        </div>
        <table>
            <tbody id="analysis-body">
            <tr><th>Impressions</th><td id="m-impr">-</td></tr>
            <tr><th>Clicks</th><td id="m-clicks">-</td></tr>
            <tr><th>Conversions</th><td id="m-conv">-</td></tr>
            <tr><th>CTR</th><td id="m-ctr">-</td></tr>
            <tr><th>CPC</th><td id="m-cpc">-</td></tr>
            <tr><th>CPA</th><td id="m-cpa">-</td></tr>
            <tr><th>CR</th><td id="m-cr">-</td></tr>
            <tr><th>ROI</th><td id="m-roi">-</td></tr>
            </tbody>
        </table>
    </div>

    <!-- Рекомендации -->
    <div class="card tab-content" id="tab-recommendations">
        <h2 style="margin-top: 0; margin-bottom: 8px;">Рекомендации</h2>
        <p style="margin-top: 0; margin-bottom: 12px; color: #6b7280;">
            Интеллектуальные рекомендации по оптимизации
        </p>

        <h3 style="margin-top: 0; margin-bottom: 10px;">⭐ Топ каналы по эффективности</h3>
        <table>
            <thead>
            <tr>
                <th>Ранг</th>
                <th>Канал</th>
                <th>ROI</th>
            </tr>
            </thead>
            <tbody id="top-channels-body">
            <tr><td colspan="3">Загрузка...</td></tr>
            </tbody>
        </table>

        <h3 style="margin-top: 20px; margin-bottom: 10px;">💰 Рекомендуемое распределение бюджета</h3>
        <div class="form-group">
            <label class="form-label">Общий бюджет ($)</label>
            <input type="number" id="budget-total" min="0" step="1" value="10000">
        </div>
        <button class="btn btn-secondary" onclick="loadBudgetRecommendations()">📊 Получить рекомендации</button>

        <table style="margin-top: 14px;">
            <thead>
            <tr>
                <th>Кампания</th>
                <th>Рекомендуемый бюджет</th>
                <th>%</th>
                <th>ROI</th>
            </tr>
            </thead>
            <tbody id="budget-body">
            <tr><td colspan="4">Пока нет данных</td></tr>
            </tbody>
        </table>
    </div>
</div>

<script>
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = {
        dashboard: document.getElementById('tab-dashboard'),
        campaigns: document.getElementById('tab-campaigns'),
        create: document.getElementById('tab-create'),
        analysis: document.getElementById('tab-analysis'),
        recommendations: document.getElementById('tab-recommendations'),
    };

    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            tabButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            Object.values(tabContents).forEach(el => el.classList.remove('active'));
            tabContents[btn.dataset.tab].classList.add('active');
        });
    });

    async function loadDashboard() {
        try {
            const res = await fetch('/api/dashboard/kpi');
            const json = await res.json();
            if (json.status !== 'success') return;
            const d = json.data;
            document.getElementById('kpi-spend').textContent = '$' + d.total_spend.toFixed(2);
            document.getElementById('kpi-revenue').textContent = '$' + d.total_revenue.toFixed(2);
            document.getElementById('kpi-roi').textContent = d.roi.toFixed(2) + '%';
            document.getElementById('kpi-campaigns').textContent =
                d.active_campaigns + ' / ' + d.total_campaigns;
        } catch (e) {
            console.error('kpi error', e);
        }

        try {
            const res2 = await fetch('/api/dashboard/channel-roi');
            const json2 = await res2.json();
            const body = document.getElementById('channel-roi-body');
            body.innerHTML = '';
            if (json2.status !== 'success' || !json2.data.length) {
                body.innerHTML = '<tr><td colspan="2">Нет данных</td></tr>';
                return;
            }
            json2.data.forEach(row => {
                const tr = document.createElement('tr');
                tr.innerHTML = `<td>${row.channel}</td><td>${row.roi.toFixed(2)}%</td>`;
                body.appendChild(tr);
            });
        } catch (e) {
            console.error('channel roi error', e);
        }
    }

    async function loadCampaigns() {
        const alertEl = document.getElementById('campaigns-alert');
        const body = document.getElementById('campaigns-body');
        alertEl.style.display = 'none';
        body.innerHTML = '<tr><td colspan="8">Загрузка...</td></tr>';
        try {
            const res = await fetch('/api/campaigns');
            const json = await res.json();
            if (json.status !== 'success') {
                alertEl.textContent = 'Ошибка при загрузке кампаний';
                alertEl.style.display = 'block';
                return;
            }
            body.innerHTML = '';
            if (!json.data.length) {
                body.innerHTML = '<tr><td colspan="8">Нет кампаний</td></tr>';
                return;
            }
            json.data.forEach(c => {
                const m = c.metrics || {};
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${c.name}</td>
                    <td>${c.channel}</td>
                    <td>$${c.budget.toFixed(2)}</td>
                    <td>${c.status}</td>
                    <td>${m.impressions ?? '-'}</td>
                    <td>${m.clicks ?? '-'}</td>
                    <td>${m.conversions ?? '-'}</td>
                    <td>${m.roi != null ? m.roi.toFixed(2)+'%' : '-'}</td>
                `;
                body.appendChild(tr);
            });
            // заполнить селект анализа
            const sel = document.getElementById('analysis-campaign');
            sel.innerHTML = '';
            json.data.forEach(c => {
                const opt = document.createElement('option');
                opt.value = c.id;
                opt.textContent = c.name;
                sel.appendChild(opt);
            });
        } catch (e) {
            console.error('campaigns error', e);
            alertEl.textContent = 'Ошибка при загрузке кампаний';
            alertEl.style.display = 'block';
        }
    }

    async function createCampaign() {
        const name = document.getElementById('create-name').value.trim();
        const channel = document.getElementById('create-channel').value;
        const budgetStr = document.getElementById('create-budget').value;
        const alertEl = document.getElementById('create-alert');
        alertEl.style.display = 'none';

        if (!name || !budgetStr) {
            alertEl.className = 'alert alert-error';
            alertEl.textContent = 'Заполните все поля';
            alertEl.style.display = 'block';
            return;
        }

        const budget = Number(budgetStr);
        try {
            const res = await fetch('/api/campaigns', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({name, channel, budget}),
            });
            const json = await res.json();
            if (json.status !== 'success') {
                alertEl.className = 'alert alert-error';
                alertEl.textContent = json.message || 'Ошибка при создании кампании';
                alertEl.style.display = 'block';
                return;
            }
            alertEl.className = 'alert alert-success';
            alertEl.textContent = json.message || 'Кампания создана';
            alertEl.style.display = 'block';
            loadCampaigns();
            loadDashboard();
        } catch (e) {
            console.error('create error', e);
            alertEl.className = 'alert alert-error';
            alertEl.textContent = 'Ошибка при создании кампании';
            alertEl.style.display = 'block';
        }
    }

    async function loadCampaignMetrics() {
        const sel = document.getElementById('analysis-campaign');
        const id = sel.value;
        if (!id) return;
        try {
            const res = await fetch('/api/metrics/' + encodeURIComponent(id));
            const json = await res.json();
            if (json.status !== 'success') return;
            const m = json.data.metrics;
            document.getElementById('m-impr').textContent = m.impressions;
            document.getElementById('m-clicks').textContent = m.clicks;
            document.getElementById('m-conv').textContent = m.conversions;
            document.getElementById('m-ctr').textContent = m.ctr.toFixed(2) + '%';
            document.getElementById('m-cpc').textContent = '$' + m.cpc.toFixed(2);
            document.getElementById('m-cpa').textContent = '$' + m.cpa.toFixed(2);
            document.getElementById('m-cr').textContent = m.cr.toFixed(2) + '%';
            document.getElementById('m-roi').textContent = m.roi.toFixed(2) + '%';
        } catch (e) {
            console.error('metrics error', e);
        }
    }

    async function loadTopChannels() {
        try {
            const res = await fetch('/api/recommendations/channels');
            const json = await res.json();
            const body = document.getElementById('top-channels-body');
            body.innerHTML = '';
            if (json.status !== 'success' || !json.data.length) {
                body.innerHTML = '<tr><td colspan="3">Нет данных</td></tr>';
                return;
            }
            json.data.forEach(row => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${row.rank}</td>
                    <td>${row.channel}</td>
                    <td>${row.roi.toFixed(2)}%</td>
                `;
                body.appendChild(tr);
            });
        } catch (e) {
            console.error('top channels error', e);
        }
    }

    async function loadBudgetRecommendations() {
        const totalStr = document.getElementById('budget-total').value;
        const total = Number(totalStr || '0');
        const body = document.getElementById('budget-body');
        body.innerHTML = '<tr><td colspan="4">Загрузка...</td></tr>';
        try {
            const res = await fetch('/api/recommendations/budget', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({total_budget: total}),
            });
            const json = await res.json();
            if (json.status !== 'success') {
                body.innerHTML = '<tr><td colspan="4">Ошибка рекомендаций</td></tr>';
                return;
            }
            body.innerHTML = '';
            if (!json.data.length) {
                body.innerHTML = '<tr><td colspan="4">Нет данных</td></tr>';
                return;
            }
            json.data.forEach(row => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${row.campaign_name}</td>
                    <td>$${row.recommended_budget.toFixed(2)}</td>
                    <td>${row.percentage.toFixed(1)}%</td>
                    <td>${row.roi.toFixed(2)}%</td>
                `;
                body.appendChild(tr);
            });
        } catch (e) {
            console.error('budget error', e);
        }
    }

    loadDashboard();
    loadCampaigns().then(loadCampaignMetrics);
    loadTopChannels();
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(DASHBOARD_HTML)

# --------- HELPERS / API как раньше (укороченно, но рабочие) ---------

def _campaign_to_dict(c: Campaign):
    m = c.get_latest_metrics()
    return {
        "id": c.id,
        "name": c.name,
        "channel": c.channel.value,
        "budget": c.budget,
        "status": c.status.name,
        "metrics": {} if m is None else {
            "impressions": m.impressions,
            "clicks": m.clicks,
            "conversions": m.conversions,
            "ctr": m.ctr,
            "cpc": m.cpc,
            "cpa": m.cpa,
            "cr": m.cr,
            "roi": m.roi,
            "spend": m.spend,
            "revenue": m.revenue,
        },
    }

@app.route("/api/dashboard/kpi")
def api_dashboard_kpi():
    campaigns = system.data_store.get_all_campaigns()
    total_spend = 0.0
    total_revenue = 0.0
    active = 0
    for c in campaigns:
        m = c.get_latest_metrics()
        if not m:
            continue
        total_spend += m.spend
        total_revenue += m.revenue
        if c.status == CampaignStatus.ACTIVE:
            active += 1
    roi = (total_revenue - total_spend) / total_spend * 100.0 if total_spend > 0 else 0.0
    return jsonify({
        "status": "success",
        "data": {
            "total_spend": total_spend,
            "total_revenue": total_revenue,
            "roi": roi,
            "active_campaigns": active,
            "total_campaigns": len(campaigns),
        },
    })

@app.route("/api/dashboard/channel-roi")
def api_dashboard_channel_roi():
    campaigns = system.data_store.get_all_campaigns()
    by_channel = {}
    for c in campaigns:
        m = c.get_latest_metrics()
        if not m:
            continue
        by_channel.setdefault(c.channel.value, []).append(m.roi)
    data = []
    for ch, rois in by_channel.items():
        avg = sum(rois) / len(rois) if rois else 0.0
        data.append({"channel": ch, "roi": avg})
    data.sort(key=lambda x: x["roi"], reverse=True)
    return jsonify({"status": "success", "data": data})

@app.route("/api/campaigns", methods=["GET", "POST"])
def api_campaigns():
    if request.method == "GET":
        cs = system.data_store.get_all_campaigns()
        data = [_campaign_to_dict(c) for c in cs]
        return jsonify({"status": "success", "count": len(data), "data": data})

    body = request.get_json(force=True) or {}
    name = body.get("name")
    channel_str = body.get("channel")
    budget = body.get("budget")
    if not name or not channel_str or budget is None:
        return jsonify({"status": "error", "message": "name, channel, budget required"}), 400
    try:
        channel = ChannelType(channel_str)
    except ValueError:
        channel = ChannelType[channel_str.upper()]
    budget = float(budget)
    new_id = f"c{len(system.data_store.get_all_campaigns()) + 1}"
    camp = Campaign(
        id=new_id,
        name=name,
        channel=channel,
        budget=budget,
        status=CampaignStatus.DRAFT,
        created_by=default_user,
    )
    system.data_collection.collect_campaign_data(camp)
    system.data_store.store_campaign(camp)
    return jsonify({"status": "success", "message": f'Campaign \"{name}\" created', "campaign_id": new_id})

@app.route("/api/metrics/<campaign_id>")
def api_metrics_for_campaign(campaign_id):
    c = system.data_store.get_campaign(campaign_id)
    if not c:
        return jsonify({"status": "error", "message": "Campaign not found"}), 404
    m = c.get_latest_metrics()
    if not m:
        return jsonify({"status": "error", "message": "No metrics"}), 404
    return jsonify({
        "status": "success",
        "data": {
            "campaign_id": c.id,
            "campaign_name": c.name,
            "metrics": {
                "impressions": m.impressions,
                "clicks": m.clicks,
                "conversions": m.conversions,
                "ctr": m.ctr,
                "cpc": m.cpc,
                "cpa": m.cpa,
                "cr": m.cr,
                "roi": m.roi,
                "spend": m.spend,
                "revenue": m.revenue,
            },
        },
    })

@app.route("/api/recommendations/channels")
def api_recommend_channels():
    campaigns = system.data_store.get_all_campaigns()
    rec = system.decision_support.recommend_channels(campaigns, top_n=3)
    data = []
    for i, (channel, roi) in enumerate(rec, start=1):
        data.append({"rank": i, "channel": channel.value, "roi": roi})
    return jsonify({"status": "success", "count": len(data), "data": data})

@app.route("/api/recommendations/budget", methods=["POST"])
def api_recommend_budget():
    body = request.get_json(force=True) or {}
    total_budget = float(body.get("total_budget", 10000))
    campaigns = system.data_store.get_all_campaigns()
    allocation = system.decision_support.recommend_budget_allocation(campaigns, total_budget)
    data = []
    for c in campaigns:
        rec_budget = allocation.get(c.id, 0.0)
        percent = rec_budget / total_budget * 100.0 if total_budget > 0 else 0.0
        m = c.get_latest_metrics()
        roi = m.roi if m else 0.0
        data.append({
            "campaign_id": c.id,
            "campaign_name": c.name,
            "recommended_budget": rec_budget,
            "percentage": percent,
            "roi": roi,
        })
    data.sort(key=lambda x: x["recommended_budget"], reverse=True)
    return jsonify({"status": "success", "total_budget": total_budget, "count": len(data), "data": data})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
