export function buildObsidianHref(relPath: string, vaultName = "ObsidianVault"): string {
  const cleanedPath = relPath
    .trim()
    .replace(/\\/g, "/")
    .replace(/^\/+/, "")
    .replace(/\/{2,}/g, "/");
  const vault = vaultName.trim() || "ObsidianVault";
  return `obsidian://open?vault=${encodeURIComponent(vault)}&file=${encodeURIComponent(cleanedPath)}`;
}
