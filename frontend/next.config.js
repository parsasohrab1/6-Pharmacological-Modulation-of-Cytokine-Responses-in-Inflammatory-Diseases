const path = require("path");

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  allowedDevOrigins: ["127.0.0.1"],
  turbopack: { root: path.join(__dirname) },
  async rewrites() {
    return [{ source: "/pcs-api/:path*", destination: "http://127.0.0.1:8096/:path*" }];
  },
};

module.exports = nextConfig;
