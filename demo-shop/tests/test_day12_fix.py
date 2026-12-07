"""Day 12 修复回归:幂等修复验证 + 并发不超卖验证。
跑之前先执行 bash sandbox/reset_stocks.sh 重置库存。"""

import threading
import time

import pytest
import requests


def test_idempotent_same_key(auth_headers, base_url):
    product_id = 2
    key = f"idem-{int(time.time() * 1000)}"
    headers = {**auth_headers, "X-Idempotency-Key": key}
    order = {"product_id": product_id, "quantity": 1}

    def read_stock():
        response = requests.get(f"{base_url}/products", timeout=8)
        response.raise_for_status()
        return next(
            product["stock"] for product in response.json() if product["id"] == product_id
        )

    stock_before = read_stock()
    assert stock_before >= 1, "测试前置条件：商品 2 至少有 1 件库存"

    first = requests.post(f"{base_url}/orders", headers=headers, json=order, timeout=8)
    assert first.status_code == 200, first.text
    stock_after_first = read_stock()
    assert stock_after_first == stock_before - 1, "首次下单应扣 1 件"

    replay = requests.post(f"{base_url}/orders", headers=headers, json=order, timeout=8)
    assert replay.status_code == 200, replay.text
    assert replay.json()["order_no"] == first.json()["order_no"]
    assert replay.json()["idempotent_replay"] is True
    assert read_stock() == stock_after_first, "重试不应再次扣库存"


def test_concurrent_no_oversell(auth_headers, base_url):
    """并发回归:5 线程抢最后 1 件 → 恰好 1 笔成功,库存归 0,不为负"""
    H = dict(auth_headers)
    stock = requests.get(f"{base_url}/products").json()[2]["stock"]
    if stock > 1:
        r = requests.post(
            f"{base_url}/orders",
            headers=H,
            json={"product_id": 3, "quantity": stock - 1},
        )
        assert r.status_code == 200, f"削库存失败:{r.text}"

    results = []

    def buy():
        results.append(
            requests.post(f"{base_url}/orders", headers=H, json={"product_id": 3, "quantity": 1})
        )

    threads = [threading.Thread(target=buy) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    success = [r for r in results if r.status_code == 200]
    final = requests.get(f"{base_url}/products").json()[2]["stock"]
    assert len(success) == 1, f"并发下应有且仅有 1 笔成功,实际 {len(success)} 笔"
    assert final == 0, f"库存应恰好归 0,实际 {final}"


def test_retry_after_lost_order_response(auth_headers, base_url):
    product_id = 2
    key = f"lost-reply-{time.time_ns()}"
    headers = {**auth_headers, "X-Idempotency-Key": key}
    order = {"product_id": product_id, "quantity": 1}
    observed_order = {}

    def read_stock():
        response = requests.get(f"{base_url}/products", timeout=8)
        response.raise_for_status()
        return next(product["stock"] for product in response.json()
                    if product["id"] == product_id)

    def lose_response(response, **kwargs):
        assert response.status_code == 200, response.text
        observed_order["order_no"] = response.json()["order_no"]
        response.close()
        raise requests.exceptions.ReadTimeout("simulated lost order response")

    stock_before = read_stock()
    assert stock_before >= 1, "测试前置条件：商品 2 至少有 1 件库存"

    with pytest.raises(requests.exceptions.ReadTimeout, match="simulated lost order response"):
        requests.post(
            f"{base_url}/orders", headers=headers, json=order, timeout=8,
            hooks={"response": lose_response},
        )

    assert read_stock() == stock_before - 1, "客户端超时，但首次下单已经扣库存"

    replay = requests.post(f"{base_url}/orders", headers=headers, json=order, timeout=8)
    assert replay.status_code == 200, replay.text
    assert replay.json()["order_no"] == observed_order["order_no"]
    assert replay.json()["idempotent_replay"] is True
    assert read_stock() == stock_before - 1, "重试不能再扣一次库存"
