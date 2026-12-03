#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long tokens[1024];
static char output[8192];
static int parse(char *line) {
    int count = 0;
    char *part = strtok(line, " ");
    while (part != NULL) { tokens[count++] = atoll(part); part = strtok(NULL, " "); }
    output[0] = 0;
    return count;
}
static void append(const char *value) {
    if (output[0]) strcat(output, " ");
    strcat(output, value);
}
static void append_number(long long value) {
    char text[64]; snprintf(text, sizeof(text), "%lld", value); append(text);
}
static char *expression;
static int cursor;
static long long addition(void);
static long long atom(void) {
    if (expression[cursor] == '(') {
        cursor++;
        long long value = addition();
        cursor++;
        return value;
    }
    long long value = 0;
    while (isdigit((unsigned char)expression[cursor])) value = value * 10 + expression[cursor++] - '0';
    return value;
}
static long long product(void) {
    long long value = atom();
    while (expression[cursor] == '*') { cursor++; value *= atom(); }
    return value;
}
static long long addition(void) {
    long long value = product();
    while (expression[cursor] == '+') { cursor++; value += product(); }
    return value;
}
char *solve(char *line) {
    expression = line;
    cursor = 0;
    output[0] = 0;
    long long value = addition();
    if (expression[cursor] == 0) append_number(value);
    else strcpy(output, "ERROR");
    return output;
}
