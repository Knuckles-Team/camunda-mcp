# Camunda

[Pages](https://knuckles-team.github.io/camunda-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=camunda-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/camunda-mcp)](https://pypi.org/project/camunda-mcp/) [![License](https://img.shields.io/pypi/l/camunda-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/camunda-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/camunda-mcp/actions/workflows/connector.yml)

Run and inspect business processes on Camunda 7 or Camunda 8: deployments, process instances, tasks, jobs, incidents and history.

## What you can ask

- Which process instances are stuck on an incident right now, and what is the error?
- Start the order-fulfilment process with customer id 4711 and tell me its instance id.
- What tasks are waiting for the accounting group, and which ones are overdue?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Camunda tools")`. Arbora serves this connector as the fleet server `camunda-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `camunda-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install camunda-mcp
CAMUNDA7_URL=https://camunda.example.com/engine-rest camunda-mcp --transport stdio
```

## Example

Returns the version of the Camunda 7 REST API; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "camunda-mcp",
        "tool": "camunda7_get_rest_api_version",
        "arguments": {},
    },
)
```

## Tools by purpose

411 tools; 198 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Knowledge graph | Load Camunda processes into the knowledge graph as typed nodes. | `camunda_ingest_processes` |
| Camunda 8 | Deploy resources, start and cancel process instances, work on tasks, jobs and incidents, publish messages and signals, and search instances, tasks and variables. | `camunda8_activate_jobs`, `camunda8_assign_task`, `camunda8_broadcast_signal`, `camunda8_cancel_process_instance`, `camunda8_complete_job`, `camunda8_complete_task`, `camunda8_create_process_instance`, `camunda8_create_process_instance_with_result`, `camunda8_deploy_resources`, `camunda8_fail_job`, `camunda8_get_task_variables`, `camunda8_publish_message`, `camunda8_resolve_incident`, `camunda8_search_flownode_instances`, `camunda8_search_incidents`, `camunda8_search_process_definitions`, `camunda8_search_process_instances`, `camunda8_search_tasks`, `camunda8_search_variables`, `camunda8_unassign_task`, `camunda8_update_job` |
| History and audit log | Read historic process, task, decision, job and variable records and reports, the user operation log, and configure and run history clean-up. | `camunda7_cleanup_async`, `camunda7_clear_annotation_user_operation_log`, `camunda7_delete_async_historic_query_based`, `camunda7_delete_historic_batch`, `camunda7_delete_historic_process_instance`, `camunda7_delete_historic_process_instances_async`, `camunda7_delete_historic_variable_instance`, `camunda7_delete_historic_variable_instances_of_historic_process_instance`, `camunda7_query_historic_activity_instances`, `camunda7_query_historic_activity_instances_count`, `camunda7_query_historic_details`, `camunda7_query_historic_external_task_logs`, `camunda7_query_historic_external_task_logs_count`, `camunda7_query_historic_job_logs`, `camunda7_query_historic_job_logs_count`, `camunda7_query_historic_process_instances`, `camunda7_query_historic_process_instances_count`, `camunda7_query_historic_task_instances`, `camunda7_query_historic_task_instances_count`, `camunda7_query_historic_variable_instances`, `camunda7_query_historic_variable_instances_count`, `camunda7_set_annotation_user_operation_log`, `camunda7_set_removal_time_async`, `camunda7_set_removal_time_async_historic_batch`, `camunda7_set_removal_time_async_historic_decision_instance`, `camunda7_set_retries_by_process_historic_query_based`, `camunda7_update_history_time_to_live_by_decision_definition_id`, `camunda7_update_history_time_to_live_by_decision_definition_key`, `camunda7_update_history_time_to_live_by_decision_definition_key_and_tenant`, `camunda7_update_history_time_to_live_by_process_definition_id`, `camunda7_update_history_time_to_live_by_process_definition_key`, `camunda7_update_history_time_to_live_by_process_definition_key_and_tenant_id` |
| Engine and metrics | Read engine metrics, telemetry, the REST API version, the engine names and database schema log. | `camunda7_configure_telemetry`, `camunda7_delete_task_metrics`, `camunda7_query_schema_log` |
| External tasks | Fetch and lock external tasks for a worker, complete them, report failures and errors, and set their retries and priority. | `camunda7_complete_external_task_resource`, `camunda7_extend_lock`, `camunda7_fetch_and_lock`, `camunda7_handle_bpmn_error`, `camunda7_handle_escalation`, `camunda7_handle_external_task_bpmn_error`, `camunda7_handle_failure`, `camunda7_lock`, `camunda7_query_external_tasks`, `camunda7_query_external_tasks_count`, `camunda7_set_external_task_resource_priority`, `camunda7_set_external_task_resource_retries`, `camunda7_set_external_task_retries`, `camunda7_set_external_task_retries_async_operation`, `camunda7_unlock` |
| Messages, signals and events | Deliver messages, throw signals, trigger events and read event subscriptions. | `camunda7_correlate_message_async_operation`, `camunda7_deliver_message`, `camunda7_evaluate_condition`, `camunda7_signal_execution`, `camunda7_throw_signal`, `camunda7_trigger_event` |
| Jobs | List, run and prioritise jobs and job definitions, set retries and due dates, and read job stack traces. | `camunda7_delete_job`, `camunda7_execute_job`, `camunda7_query_job_definitions`, `camunda7_query_job_definitions_count`, `camunda7_query_jobs`, `camunda7_query_jobs_count`, `camunda7_recalculate_duedate`, `camunda7_set_job_duedate`, `camunda7_set_job_priority`, `camunda7_set_job_priority_job_definition`, `camunda7_set_job_retries`, `camunda7_set_job_retries_async_operation`, `camunda7_set_job_retries_job_definition`, `camunda7_set_retries_by_process`, `camunda7_update_job_suspension_state`, `camunda7_update_suspension_state_job_definition`, `camunda7_update_suspension_state_job_definitions` |
| Decisions (DMN) | Evaluate decisions and read decision definitions, requirements, diagrams and statistics. | `camunda7_evaluate_decision_by_id`, `camunda7_evaluate_decision_by_key`, `camunda7_evaluate_decision_by_key_and_tenant` |
| Migration and modification | Generate, validate and run migration plans, modify running instances, and restart process instances. | `camunda7_execute_migration_plan`, `camunda7_execute_migration_plan_async`, `camunda7_execute_modification`, `camunda7_execute_modification_async`, `camunda7_generate_migration_plan`, `camunda7_modify_process_instance`, `camunda7_modify_process_instance_async_operation`, `camunda7_modify_process_instance_variables`, `camunda7_restart_process_instance`, `camunda7_restart_process_instance_async_operation`, `camunda7_validate_migration_plan` |
| Filters | Create, change, delete and run saved task filters. | `camunda7_create_filter`, `camunda7_delete_filter`, `camunda7_post_execute_filter_count`, `camunda7_post_execute_filter_list`, `camunda7_post_execute_filter_single_result`, `camunda7_update_filter` |
| Batches | List batches and their statistics, suspend or delete them. | `camunda7_delete_batch`, `camunda7_update_batch_suspension_state` |
| Variables | Read, set, change and delete variables of process instances, executions and tasks, including binary values. | `camunda7_delete_local_execution_variable`, `camunda7_delete_process_instance_variable`, `camunda7_delete_task_local_variable`, `camunda7_delete_task_variable`, `camunda7_modify_local_execution_variables`, `camunda7_modify_task_local_variables`, `camunda7_modify_task_variables`, `camunda7_put_local_execution_variable`, `camunda7_put_task_local_variable`, `camunda7_put_task_variable`, `camunda7_query_variable_instances`, `camunda7_query_variable_instances_count`, `camunda7_set_binary_task_local_variable`, `camunda7_set_binary_task_variable`, `camunda7_set_local_execution_variable_binary`, `camunda7_set_process_instance_variable`, `camunda7_set_process_instance_variable_binary`, `camunda7_set_variables_async_operation` |
| Tasks and forms | List, create, update, claim, complete and delete user tasks, and manage their comments, attachments, assignees, identity links and forms. | `camunda7_add_attachment`, `camunda7_add_identity_link`, `camunda7_claim`, `camunda7_complete`, `camunda7_create_comment`, `camunda7_create_task`, `camunda7_delegate_task`, `camunda7_delete_attachment`, `camunda7_delete_identity_link`, `camunda7_delete_process_instance_comment`, `camunda7_delete_process_instance_comments`, `camunda7_delete_task`, `camunda7_delete_task_comment`, `camunda7_delete_task_comments`, `camunda7_query_tasks`, `camunda7_query_tasks_count`, `camunda7_resolve`, `camunda7_set_assignee`, `camunda7_submit`, `camunda7_submit_form`, `camunda7_submit_form_by_key`, `camunda7_submit_form_by_key_and_tenant_id`, `camunda7_unclaim`, `camunda7_update_process_instance_comment`, `camunda7_update_task`, `camunda7_update_task_comment` |
| Incidents | List, create, annotate and resolve incidents. | `camunda7_clear_incident_annotation`, `camunda7_create_incident`, `camunda7_resolve_incident`, `camunda7_set_incident_annotation` |
| Process definitions and deployments | Deploy and redeploy models, read process definitions, BPMN XML, diagrams and statistics, and suspend or delete definitions. | `camunda7_create_deployment`, `camunda7_delete_deployment`, `camunda7_delete_process_definition`, `camunda7_delete_process_definitions_by_key`, `camunda7_delete_process_definitions_by_key_and_tenant_id`, `camunda7_redeploy`, `camunda7_update_process_definition_suspension_state`, `camunda7_update_process_definition_suspension_state_by_id`, `camunda7_update_process_definition_suspension_state_by_key`, `camunda7_update_process_definition_suspension_state_by_key_and_tenant_id` |
| Process instances | Start, list, query, modify, suspend and delete process instances and read their executions and activity trees. | `camunda7_delete_async`, `camunda7_delete_process_instance`, `camunda7_delete_process_instances_async_operation`, `camunda7_query_executions`, `camunda7_query_executions_count`, `camunda7_query_process_instances`, `camunda7_query_process_instances_count`, `camunda7_start_process_instance`, `camunda7_start_process_instance_by_key`, `camunda7_start_process_instance_by_key_and_tenant_id`, `camunda7_update_suspension_state`, `camunda7_update_suspension_state_async_operation`, `camunda7_update_suspension_state_by`, `camunda7_update_suspension_state_by_id` |
| Users, groups and access | Manage users, groups, tenants and authorizations, and check credentials and the password policy. | `camunda7_check_password`, `camunda7_create_authorization`, `camunda7_create_group`, `camunda7_create_group_member`, `camunda7_create_group_membership`, `camunda7_create_tenant`, `camunda7_create_user`, `camunda7_create_user_membership`, `camunda7_delete_authorization`, `camunda7_delete_group`, `camunda7_delete_group_member`, `camunda7_delete_group_membership`, `camunda7_delete_tenant`, `camunda7_delete_user`, `camunda7_delete_user_membership`, `camunda7_post_query_groups`, `camunda7_query_group_count`, `camunda7_unlock_user`, `camunda7_update_authorization`, `camunda7_update_credentials`, `camunda7_update_group`, `camunda7_update_profile`, `camunda7_update_tenant`, `camunda7_verify_user` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `CAMUNDA7_URL` | yes | Base address of the Camunda 7 REST API; the default is a server on localhost. |
| `CAMUNDA7_USERNAME` | no | User name for Camunda 7 basic authentication. |
| `CAMUNDA7_PASSWORD` | no | Password for Camunda 7 basic authentication. |
| `CAMUNDA7_TOKEN` | no | A bearer token for Camunda 7, used instead of the user name and password. |
| `CAMUNDA_PLATFORM` | no | Which platform to talk to, 7 or 8; the default is 7. |
| `CAMUNDA8_ZEEBE_REST_URL` | no | Address of the Camunda 8 Zeebe REST API, when the platform is 8. |
| `CAMUNDA8_CLIENT_ID` | no | OAuth client id for Camunda 8. |
| `CAMUNDA8_CLIENT_SECRET` | no | OAuth client secret for Camunda 8. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
