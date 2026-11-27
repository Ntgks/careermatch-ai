package com.careermatch.backend.client;

import com.careermatch.backend.dto.AiHealthResponse;
import com.careermatch.backend.exception.AiServiceUnavailableException;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestClient;

import java.net.ConnectException;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.method;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withException;

class AiServiceClientTest {

    private MockRestServiceServer mockServer;
    private AiServiceClient aiServiceClient;

    @BeforeEach
    void setUp() {
        RestClient.Builder builder = RestClient.builder()
                .baseUrl("http://localhost:8000");

        mockServer = MockRestServiceServer
                .bindTo(builder)
                .build();

        aiServiceClient = new AiServiceClient(builder.build());
    }

    @Test
    void getHealth_shouldReturnHealthResponse_whenAiServiceIsAvailable() {

        // Arrange
        mockServer.expect(requestTo("http://localhost:8000/health"))
                .andExpect(method(HttpMethod.GET))
                .andRespond(withSuccess(
                        """
                                {
                                    "status": "UP",
                                    "service": "careermatch-ai-service"
                                }
                                """,
                        MediaType.APPLICATION_JSON));

        // Act
        AiHealthResponse response = aiServiceClient.getHealth();

        // Assert
        assertNotNull(response);
        assertEquals("UP", response.status());
        assertEquals("careermatch-ai-service", response.service());

        mockServer.verify();
    }

    @Test
    void getHealth_shouldThrowException_whenAiServiceIsUnavailable() {

        // Arrange
        mockServer.expect(requestTo("http://localhost:8000/health"))
                .andExpect(method(HttpMethod.GET))
                .andRespond(withException(
                        new ConnectException("Connection refused")));

        // Act & Assert
        AiServiceUnavailableException exception = assertThrows(
                AiServiceUnavailableException.class,
                () -> aiServiceClient.getHealth());

        assertEquals(
                "AI service is currently unavailable",
                exception.getMessage());

        assertInstanceOf(
                ResourceAccessException.class,
                exception.getCause());

        mockServer.verify();
    }
}
