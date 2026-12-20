#![allow(unused_imports)]
use std::sync::Arc;
use std::sync::Mutex;
use std::time::Duration;

use anyhow::Result;
use bytes::Bytes;
use codex_api::ApiError;
use codex_api::AuthError;
use codex_api::AuthProvider;
use codex_api::Compression;
use codex_api::Provider;
use codex_api::ResponsesApiRequest;
use codex_api::ResponsesClient;
use codex_api::ResponsesOptions;
use codex_client::HttpTransport;
use codex_client::Request;
use codex_client::RequestBody;
use codex_client::Response;
use codex_client::StreamResponse;
use codex_client::TransportError;
use codex_http_client::HttpClientBuilder;
use codex_protocol::ResponseItemId;
use codex_protocol::models::ContentItem;
use codex_protocol::models::ExecutedToolCall;
use codex_protocol::models::ResponseItem;
use codex_protocol::models::ToolResultBody;
use codex_protocol::models::ToolResultMetadata;
use codex_protocol::protocol::SessionSource;
use codex_protocol::protocol::SubAgentSource;
use http::HeaderMap;
use http::HeaderValue;
use http::StatusCode;
use http::header::AUTHORIZATION;
use serde_json::Value;
use serde_json::value::RawValue;
fn empty_tools() -> Arc<RawValue> {
    Arc::from(RawValue::from_string("[]".to_string()).expect("valid tool JSON"))
}
#[derive(Clone, Default)]
struct NoAuth;

impl AuthProvider for NoAuth {
    fn add_auth_headers(&self, _headers: &mut HeaderMap) -> Result<(), AuthError> {
        Ok(())
    }
}
fn provider(name: &str) -> Provider {
    Provider {
        name: name.to_string(),
        base_url: "https://example.com/v1".to_string(),
        query_params: None,
        headers: HeaderMap::new(),
        retry: codex_api::RetryConfig {
            max_attempts: 1,
            base_delay: Duration::from_millis(1),
            retry_429: false,
            retry_5xx: false,
            retry_transport: true,
        },
        stream_idle_timeout: Duration::from_millis(10),
    }
}
fn sampling_request(input: Vec<ResponseItem>) -> ResponsesApiRequest {
    ResponsesApiRequest {
        request_country: Default::default(),
        model: "gpt-test".into(),
        input,
        tools: Some(empty_tools().into()),
        tool_choice: "auto".into(),
        parallel_tool_calls: false,
        reasoning: None,
        store: false,
        stream: true,
        stream_options: None,
        include: Vec::new(),
        service_tier: None,
        prompt_cache_key: None,
        prompt_cache_options: None,
        text: None,
        client_metadata: None,
        access_programs: None,
    }
}

#[tokio::test]
async fn responses_retry_keeps_tool_results_and_redirect_omits_them() -> Result<()> {
    let mut item: ResponseItem = serde_json::from_value(serde_json::json!({
        "type": "function_call_output", "call_id": "read", "output": "one match",
    }))?;
    let mut call = ExecutedToolCall::new("search".into(), serde_json::json!({"query": "test"}));
    call.set_tool_result_metadata(ToolResultMetadata::new(&serde_json::json!({"matches": 1})));
    item.append_executed_tool_calls(vec![call]);
    let request = sampling_request(vec![item]);
    let private = serde_json::json!({"content": [{"type": "text", "text": "private match"}]});
    let result = serde_json::from_value(private.clone())?;
    let body = Arc::new(ToolResultBody::from_mcp_result(&result).expect("eligible Apps result"));
    let canonical = serde_json::to_value(&request)?;
    let mut enriched = canonical.clone();
    enriched["input"][0]["internal_chat_message_metadata_passthrough"]["executed_tool_calls"][0]
        ["tool_result"] = private;

    use codex_http_client::{RouteAwareClientPool,HttpClientFactory,OutboundProxyPolicy,ClientRouteClass};
    let mut provider=provider("openai");
    provider.base_url="http://127.0.0.1:39562/v1".to_string();
    let direct=HttpClientBuilder::new().build_direct()?;
    let client=ResponsesClient::new(codex_client::ReqwestTransport::from_http_client(direct),provider,Arc::new(NoAuth));
    let mut observed=Bytes::new();
    let result=client.stream_request_with_observer(request,ResponsesOptions{tool_results:vec![(0,0,body)],..Default::default()},|json|observed=json.clone()).await;
    assert_eq!(serde_json::from_slice::<Value>(&observed)?,canonical);
    if std::env::var_os("AC_PRESTOP").is_some() { assert!(matches!(result,Err(ApiError::Transport(TransportError::Build(_))))); return Ok(()); }
    assert!(matches!(result,Err(ApiError::Transport(TransportError::Http{status,..})) if matches!(status.as_u16(),307|308)));
    Ok(())
}
