package com.careermatch.backend.controller;

import com.careermatch.backend.dto.AiHealthResponse;
import com.careermatch.backend.exception.AiServiceUnavailableException;
import com.careermatch.backend.exception.GlobalExceptionHandler;
import com.careermatch.backend.service.AiService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import java.net.ConnectException;

import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;
import static org.mockito.Mockito.verify;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;

class AiControllerTest {

    private MockMvc mockMvc;
    private AiService aiService;

    @BeforeEach
    void setUp() {
        aiService = mock(AiService.class);

        AiController aiController = new AiController(aiService);

        mockMvc = MockMvcBuilders
                .standaloneSetup(aiController)
                .setControllerAdvice(new GlobalExceptionHandler())
                .build();
    }

    @Test
    void getHealth_shouldReturn200_whenAiServiceIsAvailable() throws Exception {
        // Arrange
        when(aiService.getHealth()).thenReturn(
                new AiHealthResponse(
                        "UP",
                        "careermatch-ai-service"));

        // Act & Assert
        mockMvc.perform(get("/api/ai/health"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("UP"))
                .andExpect(jsonPath("$.service")
                        .value("careermatch-ai-service"));

        verify(aiService).getHealth();
    }

    @Test
    void getHealth_shouldReturn503_whenAiServiceIsUnavailable() throws Exception {

        // Arrange
        when(aiService.getHealth()).thenThrow(
                new AiServiceUnavailableException(
                        "AI service is currently unavailable",
                        new ConnectException("Connection refused")));

        // Act & Assert
        mockMvc.perform(get("/api/ai/health"))
                .andExpect(status().isServiceUnavailable())
                .andExpect(content().contentTypeCompatibleWith(
                        MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$.timestamp").exists())
                .andExpect(jsonPath("$.status").value(503))
                .andExpect(jsonPath("$.error")
                        .value("Service Unavailable"))
                .andExpect(jsonPath("$.message")
                        .value("AI service is currently unavailable"))
                .andExpect(jsonPath("$.path")
                        .value("/api/ai/health"))
                .andExpect(jsonPath("$.trace").doesNotExist());

        verify(aiService).getHealth();
    }
}
