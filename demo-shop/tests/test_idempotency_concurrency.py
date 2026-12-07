import threading
import time
from concurrent.futures import ThreadPoolExecutor
import os
import requests


def test_same_idempotency_key_sent_concurrently(auth_headers, base_url):
    last_item_id = os.getenv("QA_LAST_ITEM_PRODUCT_ID")
    product_id = int(last_item_id) if last_item_id else 2
    key = f"concurrent-idem-{time.time_ns()}"
    headers = {**auth_headers, "X-Idempotency-Key": key}
    order = {"product_id": product_id, "quantity": 1}
    start = threading.Barrier(2, timeout=5)

    def read_stock():
        response = requests.get(f"{base_url}/products", timeout=8)
        response.raise_for_status()
        return next(
            product["stock"] for product in response.json() if product["id"] == product_id
        )

    def place_order():
        start.wait()
        return requests.post(f"{base_url}/orders", headers=headers, json=order, timeout=8)

    before = read_stock()
    assert before >= 1, "测试前置条件：商品 2 至少有 1 件库存"
    if last_item_id:
        assert before == 1, f"最后一件实验要求初始库存为 1，实际为 {before}"

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(place_order)
        second = pool.submit(place_order)
        responses = [first.result(), second.result()]

    after = read_stock()
    details = [(response.status_code, response.text) for response in responses]
    assert [response.status_code for response in responses] == [200, 200], (
        f"库存 {before} → {after}，响应：{details}"
    )

    results = [response.json() for response in responses]
    assert results[0]["order_no"] == results[1]["order_no"]
    assert sum(result.get("idempotent_replay") is True for result in results) == 1
    assert after == before - 1, f"库存应该只扣 1 件，实际 {before} → {after}"
