package com.qalab.shop;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.BDDMockito.given;
import static org.mockito.Mockito.verify;

/** Controller 层测试:用 Mockito 打桩替掉真实 Service,
 *  只验证 Controller 自己的职责——收参数、调 Service、原样返回结果。 */
@ExtendWith(MockitoExtension.class)
class StockControllerTest {
    @Mock
    private StockService stockService;

    @InjectMocks
    private StockController controller;

    @Test
    void passesParametersToServiceAndReturnsItsAnswer() {
        given(stockService.canOrder(5, 5)).willReturn(true);

        StockController.StockCheck result = controller.checkStock(5, 5);

        assertTrue(result.allowed());
        verify(stockService).canOrder(5, 5);
    }

    @Test
    void returnsFalseWhenServiceRejects() {
        given(stockService.canOrder(10, 3)).willReturn(false);

        StockController.StockCheck result = controller.checkStock(10, 3);

        assertFalse(result.allowed());
    }
}
