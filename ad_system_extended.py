# ДОКУМЕНТАЦИЯ И РАСШИРЕННЫЕ ФУНКЦИИ
# Extended Components & Documentation


from typing import Callable, List, Dict, Optional
from datetime import datetime
import json


class BudgetOptimizer:
    """Оптимизатор распределения бюджета"""
    
    @staticmethod
    def optimize_allocation(campaigns: List, total_budget: float,
                          strategy: str = 'roi') -> Dict[str, float]:

        if strategy == 'roi':
            # Распределить по ROI
            total_roi = sum(
                c.get_latest_metrics().roi if c.get_latest_metrics() else 1
                for c in campaigns
            )
            
            allocation = {}
            for c in campaigns:
                roi = c.get_latest_metrics().roi if c.get_latest_metrics() else 1
                allocation[c.id] = (total_budget * roi / total_roi) if total_roi > 0 else (total_budget / len(campaigns))
            return allocation
        
        elif strategy == 'balanced':
            # Равномерное распределение
            per_campaign = total_budget / len(campaigns) if campaigns else 0
            return {c.id: per_campaign for c in campaigns}
        
        elif strategy == 'aggressive':
            # Всё в лучший канал
            best_campaign = max(
                campaigns,
                key=lambda c: c.get_latest_metrics().roi if c.get_latest_metrics() else 0
            )
            return {best_campaign.id: total_budget}


class PredictiveAnalyzer:
    """Предсказательный анализатор"""
    
    @staticmethod
    def predict_audience_behavior(segments: List, historical_data: List) -> Dict:
        """Предсказать поведение аудитории"""
        predictions = {
            'high_engagement_segments': [],
            'churn_risk': [],
            'upsell_opportunities': []
        }
        
        for segment in segments:
            if segment.response_rate > 0.5:
                predictions['high_engagement_segments'].append(segment.name)
            elif segment.response_rate < 0.2:
                predictions['churn_risk'].append(segment.name)
            else:
                predictions['upsell_opportunities'].append(segment.name)
        
        return predictions


class RealTimeMonitor:
    """Мониторинг в реальном времени"""
    
    def __init__(self):
        self.alerts: List[Dict] = []
        self.thresholds = {
            'roi_min': -20,
            'ctr_min': 0.3,
            'cpa_max': 150
        }
    
    def check_thresholds(self, campaign) -> List[Dict]:
        """Проверить пороги"""
        alerts = []
        metrics = campaign.get_latest_metrics()
        
        if metrics:
            if metrics.roi < self.thresholds['roi_min']:
                alerts.append({'type': 'roi', 'campaign': campaign.name})
            if metrics.ctr < self.thresholds['ctr_min']:
                alerts.append({'type': 'ctr', 'campaign': campaign.name})
            if metrics.cpa > self.thresholds['cpa_max']:
                alerts.append({'type': 'cpa', 'campaign': campaign.name})
        
        return alerts


class ConfigurationManager:
    """Менеджер конфигурации"""
    
    def __init__(self, config_file: str = 'config.json'):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Загрузить конфиг"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return self.get_default_config()
    
    @staticmethod
    def get_default_config() -> Dict:
        """Конфиг по умолчанию"""
        return {
            'system_name': 'Advertising Analytics System',
            'version': '1.0.0',
            'data_collection_interval': 3600,  # сек
            'alert_email': 'admin@company.com',
            'report_frequency': 'daily',
            'channels': ['google_ads', 'facebook', 'yandex'],
            'anomaly_detection': True,
            'auto_optimization': False
        }
    
    def save_config(self, config: Dict):
        """Сохранить конфиг"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)


class AuditLog:
    """Журнал аудита"""
    
    def __init__(self):
        self.logs: List[Dict] = []
    
    def log_action(self, user: str, action: str, resource: str,
                  details: Dict = None):
        """Записать действие"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user': user,
            'action': action,
            'resource': resource,
            'details': details or {}
        }
        self.logs.append(log_entry)
        print(f"📝 Записано в журнал: {user} - {action}")
    
    def export_logs(self, filename: str):
        """Экспортировать логи"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.logs, f, indent=2, ensure_ascii=False)



def example_advanced_workflow():
    """Продвинутый пример работы с системой"""
    
    print("\n" + "="*70)
    print("РАСШИРЕННЫЙ ПРИМЕР РАБОТЫ СИСТЕМЫ")
    print("="*70 + "\n")
    
    # Инициализация
    config = ConfigurationManager()
    audit = AuditLog()
    optimizer = BudgetOptimizer()
    predictor = PredictiveAnalyzer()
    monitor = RealTimeMonitor()
    
    print("✓ Все компоненты инициализированы")
    print(f"✓ Конфигурация: {config.config['system_name']}")
    print(f"✓ Версия: {config.config['version']}\n")
    
    # Пример 1: Оптимизация бюджета
    print("="*70)
    print("ПРИМЕР 1: Оптимизация бюджета")
    print("="*70)
    
    # Создаём кампании для примера
    from ad_analytics_system import Campaign, ChannelType, CampaignStatus, User, UserRole
    
    user = User("u1", "Test User", UserRole.MARKETER, "test@test.com")
    
    campaigns = [
        Campaign("c1", "Google Ads", ChannelType.GOOGLE_ADS, 5000, CampaignStatus.ACTIVE, user),
        Campaign("c2", "Facebook", ChannelType.FACEBOOK, 3000, CampaignStatus.ACTIVE, user),
    ]
    
    # Добавим метрики для примера
    from ad_analytics_system import CampaignMetrics
    campaigns[0].add_metrics(CampaignMetrics(10000, 500, 50, 2500, 7500))
    campaigns[1].add_metrics(CampaignMetrics(8000, 300, 30, 2000, 5000))
    
    # Оптимизируем
    allocation = optimizer.optimize_allocation(campaigns, total_budget=10000, strategy='roi')
    print("\n💰 Оптимальное распределение бюджета (по ROI):")
    for cid, budget in allocation.items():
        print(f"   {cid}: ${budget:.2f}")
    
    audit.log_action("system", "budget_optimization", "campaigns", {'total_budget': 10000})
    
    # Пример 2: Проверка аномалий
    print("\n" + "="*70)
    print("ПРИМЕР 2: Мониторинг аномалий")
    print("="*70 + "\n")
    
    # Создаём кампанию с плохими метриками
    bad_campaign = Campaign("c3", "Bad Campaign", ChannelType.INSTAGRAM, 1000, CampaignStatus.ACTIVE, user)
    bad_campaign.add_metrics(CampaignMetrics(5000, 20, 1, 800, 400))
    
    alerts = monitor.check_thresholds(bad_campaign)
    print(f"\n⚠️  Обнаружено {len(alerts)} проблем:")
    for alert in alerts:
        print(f"   - {alert['type'].upper()} в кампании '{alert['campaign']}'")
    
    audit.log_action("system", "anomaly_detection", "bad_campaign", {'alerts_count': len(alerts)})
    
    # Пример 3: Предсказание поведения
    print("\n" + "="*70)
    print("ПРИМЕР 3: Предсказание поведения аудитории")
    print("="*70 + "\n")
    
    from ad_analytics_system import AudienceSegment
    
    segments = [
        AudienceSegment("s1", "Premium Users", 5000, {}, 0.8),
        AudienceSegment("s2", "Regular Users", 10000, {}, 0.5),
        AudienceSegment("s3", "At Risk", 2000, {}, 0.15),
    ]
    
    predictions = predictor.predict_audience_behavior(segments, [])
    
    print("\n🎯 Предсказания поведения:")
    for pred_type, values in predictions.items():
        print(f"   {pred_type}:")
        for val in values:
            print(f"      - {val}")
    
    # Пример 4: Экспорт логов
    print("\n" + "="*70)
    print("ПРИМЕР 4: Экспорт логов аудита")
    print("="*70 + "\n")
    
    audit.export_logs('audit_log.json')
    print(f"✓ Логи экспортированы в 'audit_log.json'")
    print(f"✓ Всего записей: {len(audit.logs)}")


if __name__ == "__main__":
    example_advanced_workflow()
