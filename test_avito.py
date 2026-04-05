import requests
import pytest
import random
import time
import sys


BASE_URL = "https://qa-internship.avito.com/api/1"

def log(message):
    
    sys.stdout.write(f"\n[LOG] {message}")
    sys.stdout.flush()

@pytest.fixture
def random_seller_id():
    
    return random.randint(111111, 999999)


def test_e2e_item_lifecycle(random_seller_id):
    
    log("--- Запуск E2E сценария ---")
    
   
    payload = {
        "sellerID": random_seller_id,
        "name": "E2E Smart TV",
        "price": 55000,
        "statistics": {"contacts": 3, "likes": 5, "viewCount": 100}
    }
    response = requests.post(f"{BASE_URL}/item", json=payload)
    assert response.status_code == 200, f"Ошибка создания: {response.text}"
    
    item_id = response.json()['status'].split(" - ")[1]
    log(f"Шаг 1: Объявление {item_id} создано.")

  
    found_in_list = False
    for i in range(10):
        time.sleep(2)
        list_resp = requests.get(f"{BASE_URL}/{random_seller_id}/item")
        if list_resp.status_code == 200 and any(item['id'] == item_id for item in list_resp.json()):
            found_in_list = True
            log(f"Шаг 2: Объявление найдено в списке на попытке {i+1}.")
            break
        log(f"Попытка {i+1}: ожидание индексации в списке...")
    
    assert found_in_list, "Объявление не появилось в списке продавца спустя 20 секунд"

  
    stat_resp = requests.get(f"{BASE_URL}/statistic/{item_id}")
    assert stat_resp.status_code == 200
    assert stat_resp.json()[0]['viewCount'] == 100
    log("Шаг 3: Статистика корректна.")

    
    final_resp = requests.get(f"{BASE_URL}/item/{item_id}")
    assert final_resp.status_code == 200
    assert final_resp.json()[0]['name'] == "E2E Smart TV"
    log("Шаг 4: Детальная информация подтверждена. E2E пройден успешно.")



def test_create_item_and_verify_by_id(random_seller_id):
  
    payload = {
        "sellerID": random_seller_id,
        "name": "QA Test Item",
        "price": 1000
    }
    
    log(f"Создание товара для продавца {random_seller_id}...")
    response = requests.post(f"{BASE_URL}/item", json=payload)
    assert response.status_code == 200
    
    item_id = response.json()['status'].split(" - ")[1]
    
  
    item_data = None
    for _ in range(5):
        time.sleep(2)
        res = requests.get(f"{BASE_URL}/item/{item_id}")
        if res.status_code == 200:
            item_data = res.json()[0]
            break
    
    assert item_data is not None, "Товар не найден по ID"
    assert item_data['sellerId'] == random_seller_id


def test_get_statistics_by_id(random_seller_id):
   
    payload = {"sellerID": random_seller_id, "name": "Stat Test", "price": 500}
    res = requests.post(f"{BASE_URL}/item", json=payload)
    item_id = res.json()['status'].split(" - ")[1]
    
    time.sleep(2) 
    response = requests.get(f"{BASE_URL}/statistic/{item_id}")
    assert response.status_code == 200
    assert "viewCount" in response.json()[0]



def test_create_item_empty_body_negative():
 
    log("Запуск негативного теста (пустое тело)...")
    response = requests.post(f"{BASE_URL}/item", json={})
    assert response.status_code == 400


def test_create_item_invalid_type_negative(random_seller_id):
    
    log("Запуск негативного теста (неверный тип цены)...")
    payload = {"sellerID": random_seller_id, "name": "Test", "price": "string"}
    response = requests.post(f"{BASE_URL}/item", json=payload)
    assert response.status_code == 400


def test_get_item_non_existent_id():
    
    invalid_id = "00000000-0000-0000-0000-000000000000"
    response = requests.get(f"{BASE_URL}/item/{invalid_id}")
    assert response.status_code == 404