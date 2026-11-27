package com.careermatch.backend.controller;

import com.careermatch.backend.dto.AiHealthResponse;
import com.careermatch.backend.service.AiService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/ai")
public class AiController {

    private final AiService aiService;

    public AiController(AiService aiService) {
        this.aiService = aiService;
    }

    @GetMapping("/health")
    public AiHealthResponse getHealth() {
        return aiService.getHealth();
    }

}
