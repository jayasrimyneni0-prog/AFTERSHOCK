package com.aftershock.dashboard;
import java.util.List;
public record IncidentView(String incident_id, String title, String service, String severity, List<String> retrieved_memories, String recommendation, String memory_status, String model_status) {}
