# ais-inbound-privepoint

AI Chat and Voice Inbound (Point and Privileges), developed with Kore.ai Agent Platform and Artemis CLI.

## Repository layout

```text
.
├── .github/            # Copilot instructions and reusable prompts
├── .vscode/mcp.json    # Existing VS Code MCP configuration
├── agents/             # Agent design, SOPs, and test specifications
├── docs/               # Requirements, architecture, and standards
├── shared/             # Shared SOPs, schemas, and business rules
├── integrations/       # API, MCP, and backend specifications
├── evaluations/        # Test cases, expected results, and reports
├── platform/           # Environment-specific non-secret documentation
└── artemis/            # CLI-exported packages (created on first export)
```

The agent and architecture documents are draft templates, not live platform resources. Keep the CLI-generated package together under `artemis/`; do not rearrange its internal layout. Review exports, environment documentation, and reports for secrets and sensitive data before committing them.

See [Artemis Platform Status](docs/artemis-platform-status.md) for verified platform changes, agent versions, and outstanding dependencies.

## Setup

1. Install Node.js 22 or later. The commands below use `npx` and Artemis CLI 1.0.0.
2. Create a local `.env` with `AGENTS_URL` set to the platform URL provided by your administrator. `.env` is ignored by Git. The VS Code MCP configuration reads it via `envFile`; this editor-specific option may not be forwarded to the Copilot harness.
3. Configure the CLI service URLs for your environment. Use the same base URL for each only when your administrator confirms they are the same; do not append `/api`.

	```sh
	npx -y @koreai/artemis-platform-cli@1.0.0 config set apiUrl <platform-url>
	npx -y @koreai/artemis-platform-cli@1.0.0 config set runtimeApiUrl <runtime-url>
	npx -y @koreai/artemis-platform-cli@1.0.0 config set searchAiApiUrl <search-url>
	npx -y @koreai/artemis-platform-cli@1.0.0 login
	npx -y @koreai/artemis-platform-cli@1.0.0 whoami
	```

4. List and select the intended workspace and project. Confirm the environment and project before making changes.

	```sh
	npx -y @koreai/artemis-platform-cli@1.0.0 workspaces list
	npx -y @koreai/artemis-platform-cli@1.0.0 workspaces select <workspace-id>
	npx -y @koreai/artemis-platform-cli@1.0.0 projects list
	npx -y @koreai/artemis-platform-cli@1.0.0 projects select <project-slug>
	npx -y @koreai/artemis-platform-cli@1.0.0 projects current
	```

Replace placeholders with values from your environment. Each team member signs in with their own account; never commit tokens or credentials.

## Team workflow

1. Create a branch and agree on the target environment and project. Use a non-production project for development.
2. Export the project package when establishing or refreshing the baseline. Export only after reviewing local changes so they are not accidentally overwritten.

	```sh
	npx -y @koreai/artemis-platform-cli@1.0.0 export --project <project-id> --output ./artemis --all-layers
	```

3. Make focused changes in the generated package. After changing package files, recompute its lockfile and verify it:

	```sh
	npx -y @koreai/artemis-platform-cli@1.0.0 lockfile recompute ./artemis/<project-slug>
	npx -y @koreai/artemis-platform-cli@1.0.0 lockfile recompute ./artemis/<project-slug> --check
	npx -y @koreai/artemis-platform-cli@1.0.0 verify ./artemis/<project-slug>
	```

4. Preview an import to the intended development project before applying anything:

	```sh
	npx -y @koreai/artemis-platform-cli@1.0.0 import ./artemis/<project-slug> --project <project-id> --dry-run
	```

5. Review the preview and run relevant agent tests or evaluations. Submit a pull request containing the package and updated lockfile; review changes and sensitive data before merging. Applying imports or deploying requires the team's approval and the correct target environment.

The repository does not yet contain an exported project package. CLI commands that inspect or verify a package require an export first. CLI login and project selection are per-user and separate from MCP authentication.

## References

- [Install the Artemis CLI](https://docs.kore.ai/agent-platform/cli)
- [Use the Artemis CLI](https://docs.kore.ai/agent-platform/use-cli)
