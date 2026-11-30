package com.qalab.shop;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class StockController {
    private final StockService stockService;

    public StockController(StockService stockService) {
        this.stockService = stockService;
    }

    @GetMapping("/api/stock/check")
    public StockCheck checkStock(@RequestParam("stock") int stock,
                                 @RequestParam("quantity") int quantity) {
        return new StockCheck(stockService.canOrder(stock, quantity));
    }

    public record StockCheck(boolean allowed) {}
}
