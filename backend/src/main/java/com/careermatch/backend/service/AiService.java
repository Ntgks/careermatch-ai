package com.careermatch.backend.service;

import com.careermatch.backend.client.AiServiceClient;
import com.careermatch.backend.dto.AiHealthResponse;
import org.springframework.stereotype.Service;

@Service
public class AiService {

    private final AiServiceClient aiServiceClient;

    public AiService(AiServiceClient aiServiceClient) {
        this.aiServiceClient = aiServiceClient;
    }

    public AiHealthResponse getHealth() {
        return aiServiceClient.getHealth();
    }
}
