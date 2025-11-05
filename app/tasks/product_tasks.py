from app.tasks.celery_app import celery_app
from typing import Dict, Any

@celery_app.task(name="update_product_stock")
def update_product_stock(product_id: int, new_stock: int) -> Dict[str, Any]:
    # This is a mock task - in real implementation, you might want to 
    # sync with external inventory system
    return {
        "product_id": product_id,
        "new_stock": new_stock,
        "status": "updated"
    }

@celery_app.task(name="send_low_stock_alert")

def test_celery_task():
    return "Celery is working!"
def send_low_stock_alert(product_id: int, current_stock: int) -> Dict[str, Any]:
    # Mock implementation - in real world, you might want to send emails or notifications
    return {
        "product_id": product_id,
        "current_stock": current_stock,
        "alert_sent": True
    }