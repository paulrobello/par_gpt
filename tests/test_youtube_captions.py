"""Exercise PAR GPT's caption tools against the installed Core and caption packages."""

from unittest.mock import MagicMock, patch

import pytest
from youtube_transcript_api import FetchedTranscript, FetchedTranscriptSnippet, YouTubeTranscriptApi

from par_gpt.ai_tools import ai_tools


@pytest.fixture
def caption_fetch():
    transcript = FetchedTranscript(
        snippets=[
            FetchedTranscriptSnippet(text="First line", start=0.0, duration=1.0),
            FetchedTranscriptSnippet(text="Second\nline", start=1.0, duration=1.0),
        ],
        video_id="test_video",
        language="English",
        language_code="en",
        is_generated=False,
    )
    with patch.object(YouTubeTranscriptApi, "fetch", autospec=True, return_value=transcript) as fetch:
        yield fetch


def test_youtube_transcript_tool_fetches_plain_text(caption_fetch) -> None:
    result = ai_tools.ai_youtube_get_transcript.invoke({"video_id": "test_video"})

    assert result == "First line Second line"
    caption_fetch.assert_called_once()
    assert caption_fetch.call_args.args[1:] == ("test_video",)
    assert caption_fetch.call_args.kwargs == {"languages": ["en"]}


@pytest.mark.parametrize("fetch_transcript", [False, True])
def test_youtube_search_tool_respects_transcript_option(caption_fetch, fetch_transcript: bool) -> None:
    youtube = MagicMock()
    search = youtube.search.return_value.list
    search.return_value.execute.return_value = {
        "items": [
            {
                "id": {"videoId": "test_video"},
                "snippet": {
                    "title": "Test video",
                    "publishedAt": "2026-01-02T00:00:00Z",
                    "channelId": "test_channel",
                    "description": "Test description",
                },
            },
        ],
    }
    with patch("googleapiclient.discovery.build", return_value=youtube):
        results = ai_tools.ai_youtube_search.invoke(
            {"query": "test query", "max_results": 1, "fetch_transcript": fetch_transcript}
        )

    assert len(results) == 1
    assert results[0]["title"] == "Test video"
    assert search.call_args.kwargs["videoCaption"] == ("closedCaption" if fetch_transcript else "any")
    if fetch_transcript:
        assert results[0]["raw_content"] == "First line Second line"
        caption_fetch.assert_called_once()
        assert caption_fetch.call_args.args[1:] == ("test_video",)
    else:
        caption_fetch.assert_not_called()
