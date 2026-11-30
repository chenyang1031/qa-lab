package com.qalab.shop;

import org.springframework.stereotype.Service;


@Service
public class StockService {
    public boolean canOrder(int stock, int quantity) {
        return quantity > 0 && stock >= quantity;
    }
}
