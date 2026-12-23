// @vitest-environment jsdom
import { beforeEach, describe, expect, it } from "vitest";
import { exportLocalData, importLocalData } from "./storage";

beforeEach(()=>localStorage.clear());

describe("local data backup",()=>{
  it("exports and restores the supported workspace records",()=>{
    localStorage.setItem("cheeku-infinity:theme","light");
    localStorage.setItem("cheeku-infinity:saved",JSON.stringify(["keysweep","sentinel_audit"]));
    localStorage.setItem("cheeku-infinity:notes:v1",JSON.stringify([{id:"hello",title:"Hello",content:"Local note",tags:["demo"],updatedAt:"2026-01-01T00:00:00.000Z"}]));
    const backup=exportLocalData();
    localStorage.clear();
    expect(importLocalData(backup)).toBe(3);
    expect(localStorage.getItem("cheeku-infinity:theme")).toBe("light");
    expect(JSON.parse(localStorage.getItem("cheeku-infinity:saved")||"[]")).toContain("keysweep");
  });
  it("rejects unsupported keys and malformed records",()=>{
    expect(()=>importLocalData({schemaVersion:2,entries:{"evil:key":"{}"}})).toThrow();
    expect(()=>importLocalData({schemaVersion:2,entries:{"cheeku-infinity:saved":'["not-a-tool"]'}})).toThrow();
  });
});