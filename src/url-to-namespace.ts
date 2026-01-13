import { Clipboard, LaunchProps, showToast, Toast } from "@raycast/api";

interface CommandArguments {
  url: string;
}

function extractNamespace(url: string): string | null {
  // Match pattern: /organizations/{orgId}/workspaces/{wsId}
  const regex = /\/organizations\/([^/]+)\/workspaces\/([^/]+)/;
  const match = url.match(regex);

  if (!match) {
    return null;
  }

  const orgId = match[1];
  const wsId = match[2];

  return `org-${orgId}-ws-${wsId}`.toLowerCase().replace(/_/g, "-");
}

export default async function Command(props: LaunchProps<{ arguments: CommandArguments }>) {
  const { url } = props.arguments;

  if (!url) {
    await showToast({
      style: Toast.Style.Failure,
      title: "No URL Provided",
      message: "Please enter a Kognitos URL.",
    });
    return;
  }

  const namespace = extractNamespace(url);

  if (!namespace) {
    await showToast({
      style: Toast.Style.Failure,
      title: "Invalid URL",
      message: "Could not extract organization and workspace from URL.",
    });
    return;
  }

  await Clipboard.copy(namespace);

  await showToast({
    style: Toast.Style.Success,
    title: "Namespace Copied",
    message: namespace,
  });
}
