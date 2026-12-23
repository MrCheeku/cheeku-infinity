import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";

const gradlePath=resolve(process.cwd(),"android","app","build.gradle");
const storePath=process.env.ANDROID_KEYSTORE_PATH;
const storePassword=process.env.ANDROID_KEYSTORE_PASSWORD;
const keyAlias=process.env.ANDROID_KEY_ALIAS;
const keyPassword=process.env.ANDROID_KEY_PASSWORD;
if(!storePath||!storePassword||!keyAlias||!keyPassword) throw new Error("Android release signing environment is incomplete.");
let gradle=await readFile(gradlePath,"utf8");
if(gradle.includes("signingConfigs.cheekuRelease")) throw new Error("Release signing config is already present.");
const androidBlock=/android\s*\{/;
if(!androidBlock.test(gradle)) throw new Error("Could not find the Android Gradle configuration block.");
const signingConfig=`
    signingConfigs {
        cheekuRelease {
            storeFile file(System.getenv("ANDROID_KEYSTORE_PATH"))
            storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
            keyAlias System.getenv("ANDROID_KEY_ALIAS")
            keyPassword System.getenv("ANDROID_KEY_PASSWORD")
        }
    }
`;
gradle=gradle.replace(androidBlock,(match)=>match+signingConfig);
const releaseBlock=/buildTypes\s*\{\s*release\s*\{/;
if(!releaseBlock.test(gradle)) throw new Error("Could not find the release build type block.");
gradle=gradle.replace(releaseBlock,(match)=>match+"\n            signingConfig signingConfigs.cheekuRelease");
await writeFile(gradlePath,gradle,"utf8");
console.log("Configured release signing from protected environment variables.");
