from signalfusion.evaluation.final_report import markdown_html,table


def test_report_renderer_preserves_evidence_tables_links_and_escapes_code():
    source=table(['Technology','Value'],[['A','1']])+'\n[Evidence](../../outputs/file.csv)\n```sh\n<not markup>\n```\n'
    rendered=markdown_html(source)
    assert '<th>Technology</th>' in rendered and '<td>1</td>' in rendered
    assert 'href="../../outputs/file.csv"' in rendered
    assert '&lt;not markup&gt;' in rendered
