import type { CapacitorConfig } from "@capacitor/cli";

const config: CapacitorConfig = {
  appId: "com.cheekuinfinity.app",
  appName: "Cheeku Infinity",
  webDir: "dist",
  bundledWebRuntime: false,
  server: { androidScheme: "https" },
  plugins: {
    SplashScreen: { launchShowDuration: 0 },
    Filesystem: { requestLegacyExternalStorage: false }
  }
};

export default config;