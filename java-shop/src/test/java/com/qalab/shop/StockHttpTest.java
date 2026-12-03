package com.qalab.shop;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.BooleanNode;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class StockHttpTest {

    @Autowired
    private TestRestTemplate http;

    @Test
    void allowsOrderWhenStockExactlyMatchesQuantity() {
        ResponseEntity<JsonNode> response = http.getForEntity(
                "/api/stock/check?stock=5&quantity=5",
                JsonNode.class
        );

        assertEquals(HttpStatus.OK, response.getStatusCode());

        JsonNode body = response.getBody();
        assertNotNull(body);
        assertEquals(BooleanNode.TRUE, body.path("allowed"));
    }
    @Test
    void rejectsOrderWhenStockIsInsufficient() {
        ResponseEntity<JsonNode> response = http.getForEntity(
                "/api/stock/check?stock=4&quantity=5",
                JsonNode.class
        );

        assertEquals(HttpStatus.OK, response.getStatusCode());

        JsonNode body = response.getBody();
        assertNotNull(body);
        assertEquals(BooleanNode.FALSE, body.path("allowed"));
    }
    @Test
    void returnsBadRequestWhenQuantityIsMissing() {
        ResponseEntity<String> response = http.getForEntity(
                "/api/stock/check?stock=5",
                String.class
        );

        assertEquals(HttpStatus.BAD_REQUEST, response.getStatusCode());
    }
}