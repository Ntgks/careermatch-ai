package com.careermatch.backend.client;

import com.careermatch.backend.dto.AiHealthResponse;
import com.careermatch.backend.exception.AiServiceUnavailableException;

import org.springframework.stereotype.Component;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestClient;

@Component
public class AiServiceClient {

    private final RestClient aiRestClient;

    public AiServiceClient(RestClient aiRestClient) {
        this.aiRestClient = aiRestClient;
    }

    public AiHealthResponse getHealth() {
        try {
            return aiRestClient.get()
                    .uri("/health")
                    .retrieve()
                    .body(AiHealthResponse.class);
        } catch (ResourceAccessException e) {
            throw new AiServiceUnavailableException(
                    "AI service is currently unavailable", e);
        }
    }

}
