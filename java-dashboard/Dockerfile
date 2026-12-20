# Build the Spring Boot application with Java 17 and Maven.
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /workspace

COPY pom.xml .
COPY src ./src
RUN mvn --batch-mode --no-transfer-progress -DskipTests package

# Run the packaged application on a lightweight Java 17 image.
FROM eclipse-temurin:17-jre
WORKDIR /app

COPY --from=build /workspace/target/dashboard-0.1.0.jar /app/app.jar

EXPOSE 8080
ENTRYPOINT ["sh", "-c", "java -Dserver.port=${PORT:-8080} -jar /app/app.jar"]
