# Local MCP tools: offline and dry-run only

The local MCP server provides three tools:

- ssg_get_network_status: reports the repository boundary and disabled
  capabilities without probing external accounts.
- ssg_validate_copy: checks proposed text against copy policy.
- ssg_stage_dry_run_task: writes a local SQLite staging record.

It does not post to social networks, invite agents, call Telegram, access Stripe,
read the credential vault, send invoices, execute paid LLM calls, or make
payments. A staged task is not a sent invitation, published post, registered
agent, conversion or sale.

## Install

Use Python 3.11 or newer. From the repository root:

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements-mcp.txt

On Windows PowerShell, activate with:

    .venv\Scripts\Activate.ps1

## Run locally

    python tools/ssg_local_mcp_server.py

The server uses the MCP stdio transport. It is intended to be launched by a
local MCP-capable desktop client. It does not listen on a public network
interface and does not create a tunnel.

## Desktop client configuration template

Use the absolute path to the checked-out repository on the local computer:

    {
      "mcpServers": {
        "ssg-agent-network": {
          "command": "/absolute/path/to/repository/.venv/bin/python",
          "args": ["/absolute/path/to/repository/tools/ssg_local_mcp_server.py"]
        }
      }
    }

A remote ChatGPT connector requires a separately hosted HTTPS MCP endpoint and
explicit authentication. Do not expose this stdio server through an unauthenticated
tunnel. Mobile clients cannot launch a process from a local workstation.

## Local queue

Dry-run records are written to:

    ~/.ssg_agent_network/staged_tasks.sqlite3

The database is local to the operator's machine. Do not upload it to the public
repository; it may contain draft copy and operator labels.
