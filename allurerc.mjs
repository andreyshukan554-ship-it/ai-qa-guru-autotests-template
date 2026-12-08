// Настройки отчета Allure 3: https://allurereport.org/docs/v3/
import { defineConfig } from "allure";

export default defineConfig({
  name: "BookShelf: UI + API",
  output: "./allure-report",
  historyPath: "./.allure/history.jsonl",
  variables: {
    "Стенд": process.env.BOOKSHELF_URL || "https://qahacking.up.railway.app",
  },
  plugins: {
    awesome: {
      options: {
        reportName: "BookShelf: UI + API",
        reportLanguage: "ru",
        groupBy: ["epic", "feature"],
      },
    },
  },
});
