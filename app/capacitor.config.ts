import type { CapacitorConfig } from "@capacitor/cli";

const config: CapacitorConfig = {
  appId: "com.cheekuinfinity.app",
  appName: "Cheeku Infinity",
  webDir: "dist",
  server: { androidScheme: "https" }
};

export default config;
