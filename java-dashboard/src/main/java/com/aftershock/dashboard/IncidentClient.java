package com.aftershock.dashboard;

import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

@Service
public class IncidentClient {
    private final RestClient client;

    public IncidentClient(@Value("${aftershock.api-url:http://localhost:8000}") String url) {
        this.client = RestClient.builder().baseUrl(url).build();
    }

    public IncidentView analyze(Map<String, String> body) {
        return client.post()
                .uri("/incidents/analyze")
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(IncidentView.class);
    }

    public boolean healthy() {
        try {
            client.get().uri("/health").retrieve().toBodilessEntity();
            return true;
        } catch (Exception ex) {
            return false;
        }
    }
}
