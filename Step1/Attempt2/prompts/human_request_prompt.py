USER_PROMPT = """
<code_snippet_one>
```java
{fixed_code}
```
</code_snippet_one>

<code_snippet_two>
```java
{buggy_code}
```
</code_snippet_two>

Provide me ONLY the list with all modifications to transform code snippet one into code snippet two.
Format your final answer as a single line, enclosed in square brackets. Each entry must follow the `<Operation> <ComponentType>` format. Separate multiple entries with a semicolon.
    """