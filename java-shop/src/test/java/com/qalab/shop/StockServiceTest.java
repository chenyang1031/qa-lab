package com.qalab.shop;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class StockServiceTest {
    private final StockService service = new StockService();

    @Test
    void allowsOrderWhenStockExactlyMatchesQuantity() {
        assertTrue(service.canOrder(5, 5));
    }

    @Test
    void rejectsOrderWhenStockIsInsufficient() {
        assertFalse(service.canOrder(4, 5));
    }

    @ParameterizedTest(name = "库存{0}件,买{1}件 → 预期{2}")
    @CsvSource({
        "5, 5, true",       // 边界:恰好相等(变异实验抓过的那侧)
        "4, 5, false",      // 边界:差 1 件
        "100, 100, true",   // 大数相等
        "0, 1, false",      // 零库存
        "5, 0, false",      // 买 0 件
        "5, -1, false",     // 买负数
        "6, 3, true"        // 正常购买(我加的作业行)
    })
    void stockBoundaryMatrix(int stock, int quantity, boolean expected) {
        assertEquals(expected, service.canOrder(stock, quantity));
    }
}
