package com.qalab.api;

import org.testng.annotations.Test;

import static io.restassured.RestAssured.given;
import static org.hamcrest.Matchers.equalTo;
import org.testng.annotations.DataProvider;

public class StockApiTest {

    @DataProvider(name = "stockCases")
    public Object[][] stockCases() {
        return new Object[][] {
            {5, 5, true},
            {4, 5, false},
            {5, 0, false}
        };
    }

    @Test(dataProvider = "stockCases")
    public void checksStock(int stock, int quantity, boolean expectedAllowed) {
        given()
            .baseUri(System.getProperty("baseUrl", "http://127.0.0.1:18011"))
            .queryParam("stock", stock)
            .queryParam("quantity", quantity)
            .when()
            .get("/api/stock/check")
            .then()
            .statusCode(200)
            .body("allowed", equalTo(expectedAllowed));
    }
}
