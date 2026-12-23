import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";
import starlightThemeNova from "starlight-theme-nova";
import sitemap from "@astrojs/sitemap";
import starlightLinksValidator from "starlight-links-validator";
import starlightScrollToTop from "starlight-scroll-to-top";
import { satteri } from "@astrojs/markdown-satteri";
import { menuPath } from "./src/plugins/menu-path.mjs";

// https://astro.build/config
export default defineConfig({
  site: "https://gpgfrontend.bktus.com",
  markdown: {
    processor: satteri({ hastPlugins: [menuPath()] }),
  },
  integrations: [
    starlight({
      plugins: [
        starlightThemeNova({
          nav: [
            { label: "Download", href: "/overview/downloads/" },
            { label: "FAQ", href: "/overview/faq/" },
            { label: "Release Notes", href: "/overview/release-notes/" },
          ],
        }),
        starlightLinksValidator(),
        starlightScrollToTop({ tooltipText: "Back to top", threshold: 800 }),
      ],
      title: "GpgFrontend",
      // Settings, messages and fields are h4 headings on the long pages.
      tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 4 },
      description: "A Free, Easy-to-Use, Cross-Platform OpenPGP Crypto Tool.",
      lastUpdated: true,
      head: [
        {
          tag: "meta",
          attrs: {
            property: "og:image",
            content: "https://gpgfrontend.bktus.com/images/og-default.png",
          },
        },
        {
          tag: "meta",
          attrs: { property: "og:image:width", content: "1200" },
        },
        {
          tag: "meta",
          attrs: { property: "og:image:height", content: "630" },
        },
        {
          tag: "meta",
          attrs: {
            property: "og:image:alt",
            content: "GpgFrontend, a free, cross-platform OpenPGP crypto tool.",
          },
        },
        {
          tag: "meta",
          attrs: {
            name: "twitter:image",
            content: "https://gpgfrontend.bktus.com/images/og-default.png",
          },
        },
        {
          tag: "script",
          attrs: { src: "/scripts/lightbox.js", defer: true },
        },
      ],
      logo: {
        src: "./src/assets/logo.svg",
      },
      favicon: "/images/favicon.ico",
      social: [
        {
          icon: "github",
          label: "GitHub",
          href: "https://github.com/saturneric/GpgFrontend",
        },
      ],
      editLink: {
        baseUrl: "https://github.com/saturneric/GpgFrontend-Manual/edit/main/",
      },
      sidebar: [
        {
          label: "Overview",
          items: [{ autogenerate: { directory: "overview" } }],
        },
        {
          // Listed by hand to group the guides. A new guide page must be
          // added here; its sidebar.order is not used.
          label: "Brief Guides",
          items: [
            {
              label: "Start Here",
              items: [
                "guides/fundamental-concepts",
                "guides/understand-interface",
                "guides/generate-key",
              ],
            },
            {
              label: "Encrypt and Sign",
              items: [
                "guides/text-operations",
                "guides/file-operations",
                "guides/encrypted-notes",
                "guides/encryption-safety",
                "guides/symmetric-encrypt-decrypt",
                "guides/instant-messaging",
              ],
            },
            {
              label: "Keys",
              items: [
                "guides/import-export-key-pair",
                "guides/view-keypair-info",
                "guides/generate-use-subkey",
                "guides/key-management",
                "guides/key-group",
                "guides/key-categories",
                "guides/smart-card",
                "guides/post-quantum",
              ],
            },
            {
              label: "Share and Trust",
              items: [
                "guides/key-server-operations",
                "guides/openpgp-trust-manage",
              ],
            },
            "guides/settings",
          ],
        },
        {
          label: "Email",
          items: [{ autogenerate: { directory: "email" } }],
        },
        {
          label: "Android",
          items: [{ autogenerate: { directory: "android" } }],
        },
        {
          label: "Advanced Features",
          items: [{ autogenerate: { directory: "advanced" } }],
        },
        {
          label: "Appendix",
          collapsed: true,
          items: [{ autogenerate: { directory: "appendix" } }],
        },
        {
          label: "Extra",
          collapsed: true,
          items: [{ autogenerate: { directory: "extra" } }],
        },
      ],
      components: {
        Footer: "./src/components/Footer.astro",
      },
      customCss: ["./src/styles/custom.css"],
      expressiveCode: {
        themes: ["github-dark", "github-light"],
        styleOverrides: { codeFontSize: "0.9rem" },
        defaultProps: {
          wrap: true,
        },
      },
    }),
    sitemap({
      // The legal notice is noindex, so it stays out of the sitemap too.
      filter: (page) => new URL(page).pathname !== "/impressum/",
    }),
  ],
  output: "static",
});
