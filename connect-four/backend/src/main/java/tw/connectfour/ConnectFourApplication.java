package tw.connectfour;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.builder.SpringApplicationBuilder;

@SpringBootApplication
public class ConnectFourApplication {
    public static void main(String[] args) {
        new SpringApplicationBuilder(ConnectFourApplication.class)
                .initializers(context -> {
                    var env = context.getEnvironment();
                    String devUrl = env.getProperty("connect-four.mysql.dev-url");
                    if (devUrl != null && devUrl.equals(env.getProperty("spring.datasource.url"))
                            && "true".equalsIgnoreCase(env.getProperty("connect-four.mysql.auto-start"))) {
                        startDevelopmentDatabase();
                    }
                })
                .run(args);
    }

    // Spring 建立 Flyway 之前，先等開發用 MySQL 通過 Compose 健康檢查。
    private static void startDevelopmentDatabase() {
        var project = Path.of("").toAbsolutePath();
        if (Files.isDirectory(project.resolve("connect-four/backend"))) {
            project = project.resolve("connect-four");
        } else if (Files.isRegularFile(project.resolve("pom.xml"))) {
            project = project.getParent();
        }
        var compose = project.resolve("compose.online.yml");
        if (!Files.isRegularFile(compose) || !Files.isRegularFile(project.resolve("backend/pom.xml"))) {
            throw new IllegalStateException("找不到 compose.online.yml，請從 connect-four/backend 啟動線上後端。");
        }
        Process process;
        try {
            process = new ProcessBuilder("docker", "compose", "-f", compose.toString(),
                    "--profile", "dev", "up", "-d", "--wait", "--wait-timeout", "120", "mysql-dev")
                    .inheritIO().start();
        } catch (IOException error) {
            throw new IllegalStateException("無法執行 docker compose，請確認已安裝 Docker Compose。", error);
        }
        try {
            if (process.waitFor() != 0) {
                throw new IllegalStateException("MySQL 啟動失敗，請確認 Docker 已啟動並查看上方 Compose 訊息。");
            }
        } catch (InterruptedException interrupted) {
            process.destroy();
            Thread.currentThread().interrupt();
            throw new IllegalStateException("等待 MySQL 啟動時中斷。", interrupted);
        }
    }
}
