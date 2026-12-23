/**
 * Style menu paths such as **File** > **Workspace** > **Mail Editor**.
 *
 * Pages keep the plain Markdown form. When a ">" stands alone between two bold
 * labels, the ">" gets the class "menu-sep" and the labels get "menu-step", so
 * src/styles/custom.css can show the path as one unit. The text stays the same
 * for search, copying and screen readers.
 */
const isStrong = (node) =>
  node?.type === "element" && node.tagName === "strong";

export function menuPath() {
  return {
    name: "menu-path",
    text(node, ctx) {
      if (!/^\s*>\s*$/.test(node.value)) return;
      const siblings = ctx.parent(node).children;
      const index = ctx.indexOf(node);
      const before = siblings[index - 1];
      const after = siblings[index + 1];
      if (!isStrong(before) || !isStrong(after)) return;
      ctx.setProperty(before, "className", ["menu-step"]);
      ctx.setProperty(after, "className", ["menu-step"]);
      return {
        type: "element",
        tagName: "span",
        properties: { className: ["menu-sep"] },
        children: [{ type: "text", value: " > " }],
      };
    },
  };
}
