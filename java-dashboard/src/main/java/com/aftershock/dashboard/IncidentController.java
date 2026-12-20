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
        addFormValues(
                model,
                "Database connection pool exhausted",
                "payments-api",
                "medium",
                "Requests fail with database connection timeout after deployment.",
                "Payment requests are delayed and checkout is affected.",
                "Restarted application; service recovered temporarily."
        );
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

        // Keep exactly what the operator submitted visible in the form after analysis.
        addFormValues(model, title, service, severity, symptoms, impact, attemptedActions);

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
                    "Request failed: " + ex.getClass().getSimpleName()
                            + " - " + ex.getMessage()
            );
        }

        model.addAttribute("apiHealthy", client.healthy());
        return "index";
    }

    private void addFormValues(
            Model model,
            String title,
            String service,
            String severity,
            String symptoms,
            String impact,
            String attemptedActions) {
        model.addAttribute("title", title);
        model.addAttribute("service", service);
        model.addAttribute("severity", severity);
        model.addAttribute("symptoms", symptoms);
        model.addAttribute("impact", impact);
        model.addAttribute("attemptedActions", attemptedActions);
    }
}
