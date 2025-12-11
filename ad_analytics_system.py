
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional, Callable
from enum import Enum
import statistics
import json
from pathlib import Path

class UserRole(Enum):

    MARKETER = "marketer"
    DATA_ANALYST = "data_analyst"
    MANAGEMENT = "management"
    PARTNER_PLATFORM = "partner_platform"


class ChannelType(Enum):

    GOOGLE_ADS = "google_ads"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    YANDEX = "yandex"
    VK = "vk"
    EMAIL = "email"
    WEBSITE = "website"


class CampaignStatus(Enum):

    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    REJECTED = "rejected"


@dataclass
class User:
    """Пользователь системы"""
    id: str
    name: str
    role: UserRole
    email: str

    def __str__(self):
        return f"{self.name} ({self.role.value})"


@dataclass
class CampaignMetrics:
    """Метрики рекламной кампании"""
    impressions: int  # Показы
    clicks: int  # Клики
    conversions: int  # Конверсии
    spend: float  # Потрачено
    revenue: float  # Доход
    timestamp: datetime = field(default_factory=datetime.now)

    @property
    def ctr(self) -> float:
        """Click-Through Rate"""
        return (self.clicks / self.impressions * 100) if self.impressions > 0 else 0

    @property
    def cpc(self) -> float:
        """Cost Per Click"""
        return (self.spend / self.clicks) if self.clicks > 0 else 0

    @property
    def cpa(self) -> float:
        """Cost Per Action/Conversion"""
        return (self.spend / self.conversions) if self.conversions > 0 else 0

    @property
    def roi(self) -> float:
        """Return On Investment"""
        return ((self.revenue - self.spend) / self.spend * 100) if self.spend > 0 else 0

    @property
    def cr(self) -> float:
        """Conversion Rate"""
        return (self.conversions / self.clicks * 100) if self.clicks > 0 else 0


@dataclass
class Campaign:
    """Рекламная кампания"""
    id: str
    name: str
    channel: ChannelType
    budget: float
    status: CampaignStatus
    created_by: User
    created_at: datetime = field(default_factory=datetime.now)
    metrics: List[CampaignMetrics] = field(default_factory=list)
    creative_id: str = ""
    target_audience: str = ""

    def add_metrics(self, metrics: CampaignMetrics):
        """Добавить метрики к кампании"""
        self.metrics.append(metrics)

    def get_latest_metrics(self) -> Optional[CampaignMetrics]:
        """Получить последние метрики"""
        return self.metrics[-1] if self.metrics else None

    def get_average_metrics(self) -> Optional[Dict]:
        """Получить средние метрики"""
        if not self.metrics:
            return None
        return {
            'avg_ctr': statistics.mean([m.ctr for m in self.metrics]),
            'avg_cpc': statistics.mean([m.cpc for m in self.metrics]),
            'avg_cpa': statistics.mean([m.cpa for m in self.metrics]),
            'avg_roi': statistics.mean([m.roi for m in self.metrics]),
            'avg_cr': statistics.mean([m.cr for m in self.metrics]),
            'total_spend': sum([m.spend for m in self.metrics]),
            'total_revenue': sum([m.revenue for m in self.metrics]),
        }


@dataclass
class AudienceSegment:
    """Сегмент аудитории"""
    id: str
    name: str
    size: int  # Размер сегмента
    characteristics: Dict[str, any]  # Характеристики
    response_rate: float  # Показатель отклика (0-1)


@dataclass
class PartnerPlatform:
    """Партнёрская рекламная платформа"""
    id: str
    name: str
    channel: ChannelType
    terms: Dict[str, any]  # Условия сотрудничества
    revenue_share: float  # Доля дохода (%)
    min_budget: float
    campaigns: List[Campaign] = field(default_factory=list)
    is_satisfied: bool = True


@dataclass
class RecommendationRequest:
    """Запрос рекомендаций"""
    id: str
    requested_by: User
    campaign: Campaign
    timestamp: datetime = field(default_factory=datetime.now)
    processed: bool = False




class DataCollector(ABC):
    """Абстрактный сборщик данных"""

    @abstractmethod
    def collect(self, campaign: Campaign) -> CampaignMetrics:
        """Собрать данные по кампании"""
        pass


class GoogleAdsCollector(DataCollector):
    """Сборщик данных из Google Ads"""

    def collect(self, campaign: Campaign) -> CampaignMetrics:
        """Имитация сбора данных из Google Ads"""
        import random

        metrics = CampaignMetrics(
            impressions=random.randint(1000, 10000),
            clicks=random.randint(50, 500),
            conversions=random.randint(5, 50),
            spend=campaign.budget * random.uniform(0.1, 1.0),
            revenue=campaign.budget * random.uniform(0.8, 3.0)
        )
        return metrics


class FacebookCollector(DataCollector):
    """Сборщик данных из Facebook"""

    def collect(self, campaign: Campaign) -> CampaignMetrics:
        """Имитация сбора данных из Facebook"""
        import random

        metrics = CampaignMetrics(
            impressions=random.randint(500, 5000),
            clicks=random.randint(25, 300),
            conversions=random.randint(2, 30),
            spend=campaign.budget * random.uniform(0.05, 0.9),
            revenue=campaign.budget * random.uniform(0.5, 2.5)
        )
        return metrics


class DataCollectionSubsystem:
    """Подсистема сбора данных"""
    def __init__(self):
        self.collectors: Dict[ChannelType, DataCollector] = {
            ChannelType.GOOGLE_ADS: GoogleAdsCollector(),
            ChannelType.FACEBOOK: FacebookCollector(),
            ChannelType.INSTAGRAM: FacebookCollector(),  # Similar to Facebook

            ChannelType.YANDEX: GoogleAdsCollector(),
        }

    def collect_campaign_data(self, campaign: Campaign) -> CampaignMetrics:
        """Собрать данные кампании"""
        collector = self.collectors.get(campaign.channel)
        if not collector:
            collector = GoogleAdsCollector()

        metrics = collector.collect(campaign)
        campaign.add_metrics(metrics)
        return metrics


# ============================================================================

@dataclass
class DataStore:
    """Хранилище данных"""
    campaigns: Dict[str, Campaign] = field(default_factory=dict)
    users: Dict[str, User] = field(default_factory=dict)
    partners: Dict[str, PartnerPlatform] = field(default_factory=dict)
    audience_segments: Dict[str, AudienceSegment] = field(default_factory=dict)

    def normalize_data(self, data: any) -> any:
        """Нормализация данных"""

        return data

    def store_campaign(self, campaign: Campaign):
        """Сохранить кампанию"""
        self.campaigns[campaign.id] = campaign

    def get_campaign(self, campaign_id: str) -> Optional[Campaign]:
        """Получить кампанию"""
        return self.campaigns.get(campaign_id)

    def get_all_campaigns(self) -> List[Campaign]:
        """Получить все кампании"""
        return list(self.campaigns.values())

    def store_user(self, user: User):
        """Сохранить пользователя"""
        self.users[user.id] = user

    def get_user(self, user_id: str) -> Optional[User]:
        """Получить пользователя"""
        return self.users.get(user_id)

    def store_partner(self, partner: PartnerPlatform):
        """Сохранить партнёра"""
        self.partners[partner.id] = partner

    def get_partner(self, partner_id: str) -> Optional[PartnerPlatform]:
        """Получить партнёра"""
        return self.partners.get(partner_id)

    def store_audience_segment(self, segment: AudienceSegment):
        """Сохранить сегмент аудитории"""
        self.audience_segments[segment.id] = segment



class AnalyticsEngine:
    """Движок аналитики"""

    @staticmethod
    def identify_patterns(campaigns: List[Campaign]) -> Dict:
        """Выявить закономерности"""
        if not campaigns:
            return {}


        channel_performance = {}
        for campaign in campaigns:
            metrics = campaign.get_latest_metrics()
            if metrics:
                if campaign.channel not in channel_performance:
                    channel_performance[campaign.channel] = []
                channel_performance[campaign.channel].append(metrics.roi)


        channel_avg_roi = {
            channel: statistics.mean(rois) if rois else 0
            for channel, rois in channel_performance.items()
        }

        return {
            'best_performing_channel': max(channel_avg_roi, key=channel_avg_roi.get),
            'worst_performing_channel': min(channel_avg_roi, key=channel_avg_roi.get),
            'channel_roi': channel_avg_roi
        }

    @staticmethod
    def segment_audience(campaigns: List[Campaign]) -> List[AudienceSegment]:
        """Сегментировать аудиторию"""

        segments = []

        for channel in ChannelType:
            campaigns_by_channel = [c for c in campaigns if c.channel == channel]
            if campaigns_by_channel:
                avg_roi = statistics.mean([
                    m.roi for c in campaigns_by_channel
                    for m in [c.get_latest_metrics()] if m
                ])

                response_rate = min(1.0, avg_roi / 100)

                segment = AudienceSegment(
                    id=f"segment_{channel.value}",
                    name=f"Аудитория {channel.value}",
                    size=1000 + int(response_rate * 5000),
                    characteristics={'channel': channel.value},
                    response_rate=max(0, response_rate)
                )
                segments.append(segment)

        return segments

    @staticmethod
    def build_forecast(campaign: Campaign, days_ahead: int = 30) -> Dict:
        """Построить прогноз"""
        if not campaign.metrics:
            return {'error': 'No historical data'}

        latest = campaign.get_latest_metrics()
        avg_roi = statistics.mean([m.roi for m in campaign.metrics])


        predicted_metrics = {
            'predicted_roi_in_30_days': avg_roi * (days_ahead / 30),
            'predicted_revenue': latest.revenue * (avg_roi / 100 + 1),
            'confidence_level': min(0.95, 0.5 + len(campaign.metrics) * 0.05),
            'forecast_period_days': days_ahead
        }

        return predicted_metrics


class AnalyticsSubsystem:
    """Подсистема аналитики"""

    def __init__(self):
        self.engine = AnalyticsEngine()

    def analyze_campaigns(self, campaigns: List[Campaign]) -> Dict:
        """Анализировать кампании"""
        patterns = self.engine.identify_patterns(campaigns)
        segments = self.engine.segment_audience(campaigns)

        return {
            'patterns': patterns,
            'audience_segments': [
                {
                    'id': s.id,
                    'name': s.name,
                    'size': s.size,
                    'response_rate': s.response_rate
                }
                for s in segments
            ]
        }



class Report:
    """Отчёт"""

    def __init__(self, title: str, generated_by: User, timestamp: datetime = None):
        self.title = title
        self.generated_by = generated_by
        self.timestamp = timestamp or datetime.now()
        self.sections: List[Dict] = []

    def add_section(self, title: str, content: any):
        """Добавить раздел"""
        self.sections.append({
            'title': title,
            'content': content
        })

    def __str__(self):
        report_str = f"{'='*60}\n"
        report_str += f"ОТЧЁТ: {self.title}\n"
        report_str += f"Создан: {self.generated_by.name}\n"
        report_str += f"Дата: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
        report_str += f"{'='*60}\n\n"

        for section in self.sections:
            report_str += f"--- {section['title']} ---\n"
            if isinstance(section['content'], dict):
                for key, value in section['content'].items():
                    report_str += f"  {key}: {value}\n"
            else:
                report_str += f"{section['content']}\n"
            report_str += "\n"

        return report_str


class ReportingSubsystem:
    """Подсистема визуализации и отчётности"""

    @staticmethod
    def generate_campaign_report(campaign: Campaign, generated_by: User) -> Report:
        """Генерировать отчёт по кампании"""
        report = Report(
            title=f"Отчёт по кампании '{campaign.name}'",
            generated_by=generated_by
        )

        report.add_section("Информация о кампании", {
            'ID': campaign.id,
            'Название': campaign.name,
            'Канал': campaign.channel.value,
            'Статус': campaign.status.value,
            'Бюджет': f"${campaign.budget:.2f}"
        })

        if campaign.metrics:
            latest = campaign.get_latest_metrics()
            report.add_section("Последние показатели", {
                'Показы': latest.impressions,
                'Клики': latest.clicks,
                'Конверсии': latest.conversions,
                'CTR': f"{latest.ctr:.2f}%",
                'CPC': f"${latest.cpc:.2f}",
                'CPA': f"${latest.cpa:.2f}",
                'CR': f"{latest.cr:.2f}%",
                'ROI': f"{latest.roi:.2f}%",
                'Потрачено': f"${latest.spend:.2f}",
                'Доход': f"${latest.revenue:.2f}"
            })

        return report

    @staticmethod
    def generate_dashboard(campaigns: List[Campaign],
                          generated_by: User) -> Dict:
        """Генерировать дашборд"""
        total_spend = sum(c.get_latest_metrics().spend
                         for c in campaigns if c.get_latest_metrics())
        total_revenue = sum(c.get_latest_metrics().revenue
                           for c in campaigns if c.get_latest_metrics())

        dashboard = {
            'timestamp': datetime.now().isoformat(),
            'total_spend': f"${total_spend:.2f}",
            'total_revenue': f"${total_revenue:.2f}",
            'roi': f"{((total_revenue - total_spend) / total_spend * 100):.2f}%",
            'campaigns': [
                {
                    'name': c.name,
                    'status': c.status.value,
                    'roi': f"{c.get_latest_metrics().roi:.2f}%"
                           if c.get_latest_metrics() else "N/A"
                }
                for c in campaigns
            ]
        }

        return dashboard



class Observer(ABC):
    """Наблюдатель для паттерна Observer"""

    @abstractmethod
    def update(self, event: Dict):
        pass


class AnomalyObserver(Observer):
    """Наблюдатель за аномалиями"""

    def __init__(self):
        self.alerts: List[Dict] = []

    def update(self, event: Dict):
        """Получить обновление"""
        if event.get('type') == 'anomaly':
            self.alerts.append({
                'timestamp': datetime.now().isoformat(),
                'message': event.get('message')
            })
            print(f"⚠️  ALERT: {event.get('message')}")


class DecisionSupportSubsystem:
    """Подсистема поддержки принятия решений"""

    def __init__(self):
        self.observers: List[Observer] = []

    def add_observer(self, observer: Observer):
        """Добавить наблюдателя"""
        self.observers.append(observer)

    def notify_observers(self, event: Dict):
        """Уведомить наблюдателей"""
        for observer in self.observers:
            observer.update(event)

    def recommend_budget_allocation(self, campaigns: List[Campaign],
                                   total_budget: float) -> Dict[str, float]:
        """Рекомендовать распределение бюджета"""
        if not campaigns:
            return {}

        # Базовое распределение по ROI
        total_roi = sum(
            c.get_latest_metrics().roi if c.get_latest_metrics() else 0
            for c in campaigns
        )

        allocation = {}
        for campaign in campaigns:
            metrics = campaign.get_latest_metrics()
            roi = metrics.roi if metrics else 0
            allocation[campaign.id] = (total_budget * roi / total_roi) if total_roi > 0 else (total_budget / len(campaigns))

        return allocation

    def recommend_channels(self, campaigns: List[Campaign],
                          top_n: int = 3) -> List[Tuple[ChannelType, float]]:
        """Рекомендовать каналы"""
        channel_rois = {}

        for campaign in campaigns:
            metrics = campaign.get_latest_metrics()
            if metrics:
                if campaign.channel not in channel_rois:
                    channel_rois[campaign.channel] = []
                channel_rois[campaign.channel].append(metrics.roi)

        channel_avg_roi = {
            channel: statistics.mean(rois)
            for channel, rois in channel_rois.items()
        }

        sorted_channels = sorted(
            channel_avg_roi.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return sorted_channels[:top_n]

    def detect_anomalies(self, campaign: Campaign) -> List[Dict]:
        """Обнаружить аномалии"""
        anomalies = []

        if campaign.metrics:
            metrics = campaign.get_latest_metrics()

            # Аномалия 1: Слишком низкий CTR
            if metrics.ctr < 0.5:
                anomaly = {
                    'type': 'low_ctr',
                    'message': f"Низкий CTR ({metrics.ctr:.2f}%) в кампании {campaign.name}"
                }
                anomalies.append(anomaly)
                self.notify_observers({'type': 'anomaly', 'message': anomaly['message']})

            # Аномалия 2: Отрицательный ROI
            if metrics.roi < -10:
                anomaly = {
                    'type': 'negative_roi',
                    'message': f"Отрицательный ROI ({metrics.roi:.2f}%) в кампании {campaign.name}"
                }
                anomalies.append(anomaly)
                self.notify_observers({'type': 'anomaly', 'message': anomaly['message']})

            # Аномалия 3: Высокий CPA
            if metrics.cpa > 100:
                anomaly = {
                    'type': 'high_cpa',
                    'message': f"Высокий CPA (${metrics.cpa:.2f}) в кампании {campaign.name}"
                }
                anomalies.append(anomaly)
                self.notify_observers({'type': 'anomaly', 'message': anomaly['message']})

        return anomalies



class UISubsystem:
    """Подсистема пользовательского интерфейса"""

    def __init__(self, data_store: DataStore):
        self.data_store = data_store

    def display_campaign_info(self, campaign: Campaign):
        """Отобразить информацию о кампании"""
        print(f"\n{'='*50}")
        print(f"Кампания: {campaign.name}")
        print(f"ID: {campaign.id}")
        print(f"Канал: {campaign.channel.value}")
        print(f"Статус: {campaign.status.value}")
        print(f"Бюджет: ${campaign.budget:.2f}")

        if campaign.metrics:
            latest = campaign.get_latest_metrics()
            print(f"\nПоследние показатели:")
            print(f"  CTR: {latest.ctr:.2f}%")
            print(f"  CPC: ${latest.cpc:.2f}")
            print(f"  ROI: {latest.roi:.2f}%")
            print(f"  Потрачено: ${latest.spend:.2f}")
            print(f"  Доход: ${latest.revenue:.2f}")
        print(f"{'='*50}\n")

    def display_recommendations(self, recommendations: Dict):
        """Отобразить рекомендации"""
        print(f"\n{'*'*50}")
        print("РЕКОМЕНДАЦИИ СИСТЕМЫ")
        print(f"{'*'*50}")

        for key, value in recommendations.items():
            print(f"\n{key}:")
            if isinstance(value, dict):
                for k, v in value.items():
                    print(f"  - {k}: {v}")
            elif isinstance(value, list):
                for item in value:
                    print(f"  - {item}")
            else:
                print(f"  {value}")

        print(f"{'*'*50}\n")



class AdvertisingAnalyticsSystem:
    """Главная система интеллектуального анализа рекламы"""

    def __init__(self):
        # Инициализация подсистем
        self.data_store = DataStore()
        self.data_collection = DataCollectionSubsystem()
        self.analytics = AnalyticsSubsystem()
        self.reporting = ReportingSubsystem()
        self.decision_support = DecisionSupportSubsystem()
        self.ui = UISubsystem(self.data_store)

        # Наблюдатели
        self.anomaly_observer = AnomalyObserver()
        self.decision_support.add_observer(self.anomaly_observer)


    def analyze_campaign_effectiveness(self, marketer: User):
        """Сценарий анализа текущей эффективности кампаний"""
        print(f"\n🔍 СЦЕНАРИЙ 1: Анализ текущей эффективности кампаний")
        print(f"Запрос от: {marketer.name}\n")

        campaigns = self.data_store.get_all_campaigns()

        for campaign in campaigns:
            # Сбор данных
            metrics = self.data_collection.collect_campaign_data(campaign)
            print(f"✓ Данные собраны для кампании '{campaign.name}'")

            # Отображение информации
            self.ui.display_campaign_info(campaign)

        # Обнаружение аномалий
        print("🔎 Проверка на аномалии...")
        for campaign in campaigns:
            anomalies = self.decision_support.detect_anomalies(campaign)
            if anomalies:
                print(f"  Обнаружено {len(anomalies)} аномалий в '{campaign.name}'")


    def plan_new_campaign(self, analyst: User, campaign: Campaign,
                         total_budget: float):
        """Сценарий планирования новой кампании"""
        print(f"\n📊 СЦЕНАРИЙ 2: Планирование новой кампании")
        print(f"Запрос от: {analyst.name}")
        print(f"Новая кампания: {campaign.name}\n")

        # Сохранить кампанию
        campaign.status = CampaignStatus.DRAFT
        self.data_store.store_campaign(campaign)

        # Собрать данные
        self.data_collection.collect_campaign_data(campaign)
        print(f"✓ Данные инициализированы для '{campaign.name}'")

        # Анализ
        analysis = self.analytics.analyze_campaigns(
            self.data_store.get_all_campaigns()
        )

        # Прогноз
        forecast = self.analytics.engine.build_forecast(campaign)
        print(f"\n📈 Прогноз на 30 дней:")
        for key, value in forecast.items():
            print(f"  {key}: {value}")

        # Рекомендации по распределению бюджета
        allocation = self.decision_support.recommend_budget_allocation(
            self.data_store.get_all_campaigns(),
            total_budget
        )

        print(f"\n💰 Рекомендуемое распределение бюджета:")
        for campaign_id, budget in allocation.items():
            print(f"  {campaign_id}: ${budget:.2f}")

        # Рекомендации по каналам
        top_channels = self.decision_support.recommend_channels(
            self.data_store.get_all_campaigns(),
            top_n=3
        )

        print(f"\n📢 Топ каналы по ROI:")
        for channel, roi in top_channels:
            print(f"  {channel.value}: {roi:.2f}%")


    def monitor_and_report(self, management: User):
        """Сценарий мониторинга и отчётности"""
        print(f"\n📋 СЦЕНАРИЙ 3: Мониторинг и отчётность")
        print(f"Запрос от: {management.name}\n")

        campaigns = self.data_store.get_all_campaigns()

        # Обновить данные
        for campaign in campaigns:
            self.data_collection.collect_campaign_data(campaign)

        # Генерировать дашборд
        dashboard = self.reporting.generate_dashboard(campaigns, management)

        print("📊 ДАШБОРД:")
        for key, value in dashboard.items():
            if key != 'campaigns':
                print(f"  {key}: {value}")

        print(f"\n  Кампании:")
        for campaign_info in dashboard['campaigns']:
            print(f"    - {campaign_info['name']}: {campaign_info['status']} (ROI: {campaign_info['roi']})")

        # Генерировать отчёты
        print(f"\n📄 Генерирование отчётов...")
        for campaign in campaigns:
            report = self.reporting.generate_campaign_report(campaign, management)
            print(f"\n{report}")



    def adjust_partner_collaboration(self, management: User,
                                    analyst: User,
                                    partner: PartnerPlatform):
        """Сценарий корректировки сотрудничества с партнёром"""
        print(f"\n🤝 СЦЕНАРИЙ 4: Корректировка сотрудничества")
        print(f"Партнёр: {partner.name}")
        print(f"Канал: {partner.channel.value}\n")

        # Партнёр запрашивает условия
        print(f"💬 Партнёр запрашивает текущие условия сотрудничества...")
        print(f"  Доля дохода: {partner.revenue_share}%")
        print(f"  Минимальный бюджет: ${partner.min_budget:.2f}\n")

        # Анализ данных
        partner_campaigns = [c for c in self.data_store.get_all_campaigns()
                           if c.channel == partner.channel]

        if partner_campaigns:
            avg_roi = statistics.mean(
                [c.get_latest_metrics().roi for c in partner_campaigns
                 if c.get_latest_metrics()]
            )

            print(f"📈 Аналитик проводит анализ...")
            print(f"  Средний ROI по каналу: {avg_roi:.2f}%")

            # Решение
            if avg_roi > 50:
                decision = "ПРИНЯТО"
                print(f"\n✅ Решение: условия ПРИНЯТЫ")
                partner.is_satisfied = True
            else:
                decision = "ОТКЛОНЕНО"
                print(f"\n❌ Решение: условия ОТКЛОНЕНЫ")
                partner.is_satisfied = False
        else:
            print("⚠️  Нет данных по каналу партнёра")

    def run_demo(self):
        """Запустить демонстрацию системы"""
        print("\n" + "="*70)
        print("СИСТЕМА ИНТЕЛЛЕКТУАЛЬНОГО АНАЛИЗА РЕКЛАМНЫХ КАМПАНИЙ")
        print("Advertising Campaign Effectiveness Analysis System")
        print("="*70)

        # Создать пользователей
        marketer = User("u1", "Иван Маркетолог", UserRole.MARKETER, "ivan@company.com")
        analyst = User("u2", "Петр Аналитик", UserRole.DATA_ANALYST, "petr@company.com")
        management = User("u3", "Мария Руководитель", UserRole.MANAGEMENT, "maria@company.com")

        self.data_store.store_user(marketer)
        self.data_store.store_user(analyst)
        self.data_store.store_user(management)

        # Создать кампании
        campaign1 = Campaign(
            id="c1", name="Google Ads Q4",
            channel=ChannelType.GOOGLE_ADS,
            budget=5000, status=CampaignStatus.ACTIVE,
            created_by=marketer
        )

        campaign2 = Campaign(
            id="c2", name="Facebook Fall",
            channel=ChannelType.FACEBOOK,
            budget=3000, status=CampaignStatus.ACTIVE,
            created_by=marketer
        )

        campaign3 = Campaign(
            id="c3", name="Yandex Winter",
            channel=ChannelType.YANDEX,
            budget=4000, status=CampaignStatus.DRAFT,
            created_by=marketer
        )

        self.data_store.store_campaign(campaign1)
        self.data_store.store_campaign(campaign2)
        self.data_store.store_campaign(campaign3)

        # Создать партнёра
        partner = PartnerPlatform(
            id="p1", name="Google Ads Partner",
            channel=ChannelType.GOOGLE_ADS,
            terms={'min_cpc': 0.50},
            revenue_share=15, min_budget=1000
        )
        self.data_store.store_partner(partner)

        # ЗАПУСТИТЬ СЦЕНАРИИ

        # Сценарий 1
        self.analyze_campaign_effectiveness(marketer)
        input("\nНажмите Enter для продолжения...")

        # Сценарий 2
        self.plan_new_campaign(analyst, campaign3, 8000)
        input("\nНажмите Enter для продолжения...")

        # Сценарий 3
        self.monitor_and_report(management)
        input("\nНажмите Enter для продолжения...")

        # Сценарий 4
        self.adjust_partner_collaboration(management, analyst, partner)

        print("\n" + "="*70)
        print("✅ ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
        print("="*70 + "\n")


if __name__ == "__main__":
    system = AdvertisingAnalyticsSystem()
    system.run_demo()
