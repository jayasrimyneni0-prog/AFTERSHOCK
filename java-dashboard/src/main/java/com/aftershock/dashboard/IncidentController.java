package com.aftershock.dashboard;

import java.util.Map;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;

@Controller
public class IncidentController {
    private final IncidentClient client;

    public IncidentController(IncidentClient client) {
        this.client = client;
    }

    @GetMapping("/")
    public String index(Model model) {
        model.addAttribute("apiHealthy", client.healthy());
        return "index";
    }

    @PostMapping("/analyze")
    public String analyze(
            @RequestParam String title,
            @RequestParam String service,
            @RequestParam String severity,
            @RequestParam String symptoms,
            @RequestParam(defaultValue = "") String impact,
            @RequestParam(defaultValue = "") String attemptedActions,
            Model model) {
        try {
            var body = Map.of(
                    "title", title,
                    "service", service,
                    "severity", severity,
                    "symptoms", symptoms,
                    "impact", impact,
                    "attempted_actions", attemptedActions
            );
            model.addAttribute("result", client.analyze(body));
        } catch (Exception ex) {
            model.addAttribute(
                    "error",
                    "Python API unavailable or request failed. Start FastAPI on port 8000. ("
                            + ex.getClass().getSimpleName() + ")"
            );
        }
        model.addAttribute("apiHealthy", client.healthy());
        return "index";
    }
}
