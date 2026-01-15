import { Action, ActionPanel, List } from "@raycast/api";
import { openUrlWithToasts } from "./utils";

type LinkItem = {
  title: string;
  url: string;
};

type LinkGroup = {
  title: string; // Group label
  icon?: string; // Optional icon path
  links: LinkItem[];
};

// TODO: Customize these groups and links with the URLs and labels you want
const LINK_GROUPS: LinkGroup[] = [
  {
    title: "Apps",
    icon: "kog-new.png",
    links: [
      {
        title: "Kognitos App - Dev",
        url: "https://app.us-1.dev.kognitos.com/",
      },
      {
        title: "Kognitos App - Staging",
        url: "https://app.us-1.stg.kognitos.com/",
      },
      {
        title: "Kognitos App - Prod",
        url: "https://app.us-1.kognitos.com/",
      },
    ],
  },
  {
    title: "Signoz",
    icon: "signoz.png",
    links: [
      {
        title: "Signoz - US",
        url: "https://kognitos.us.signoz.cloud",
      },
    ],
  },
  {
    title: "ArgoCD",
    icon: "argo.png",
    links: [
      {
        title: "Argo - Dev",
        url: "https://argocd.us-1.dev.kognitos.com/applications",
      },
      {
        title: "Argo - Staging",
        url: "https://argocd.us-1.stg.kognitos.com/applications",
      },
      {
        title: "Argo - Prod",
        url: "https://argocd.us-1.prod.kognitos.com/applications",
      },
    ],
  },
];

export default function SeeKognitosLinks() {
  return (
    <List searchBarPlaceholder="Search Kognitos links...">
      {LINK_GROUPS.map((group) => (
        <List.Section key={group.title} title={group.title}>
          {group.links.map((link) => (
            <List.Item
              key={link.url}
              title={link.title}
              subtitle={link.url}
              icon={group.icon ? { source: group.icon } : undefined}
              actions={
                <ActionPanel>
                  <Action
                    title="Open in Browser"
                    onAction={async () => {
                      await openUrlWithToasts(link.url, "Opening Link...");
                    }}
                  />
                </ActionPanel>
              }
            />
          ))}
        </List.Section>
      ))}
    </List>
  );
}
