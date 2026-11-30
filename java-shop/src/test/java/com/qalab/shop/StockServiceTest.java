package com.qalab.shop;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.assertFalse;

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
}
