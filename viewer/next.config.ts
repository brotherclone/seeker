import type { NextConfig } from "next";

// Pages read the export from disk at request time and nothing else, so `output: "export"`
// stays possible later.
const config: NextConfig = {
  reactStrictMode: true,
};

export default config;
