#define _POSIX_C_SOURCE 200809L
#include "solution.h"

static char *join_parts(char **parts, size_t start, size_t end, char *buffer, size_t size) {
    size_t used = 0;
    buffer[0] = 0;
    for (size_t index = start; index < end; index++) {
        used += (size_t)snprintf(buffer + used, size - used, "%s%s", index == start ? "" : " ", parts[index]);
    }
    return buffer;
}
int main(void) {
    char *line = NULL;
    size_t capacity = 0;
    while (getline(&line, &capacity, stdin) >= 0) {
        char *rest = strchr(line, ' ') + 1;
        if (line[0] == '0' || line[0] == '1') rest[strcspn(rest, "\r\n")] = 0;
        else {
            size_t rest_length = strlen(rest);
            if (rest_length > 0 && rest[rest_length - 1] == '\n') rest[--rest_length] = 0;
            if (rest_length > 0 && rest[rest_length - 1] == '\r') rest[--rest_length] = 0;
        }
        if (line[0] == '6') printf("%lld\n", transport_probe(strtoll(rest, NULL, 10)));
        else if (line[0] == '0') puts(solve(rest));
        else if (line[0] == '1') {
            char *ir = compile_program(rest);
            puts(strcmp(ir, "UNSUPPORTED") == 0 ? ir : vm_run_ir(ir));
        } else if (line[0] == '2') puts(solve_control(rest));
        else {
            if (line[0] == '4' && strtoull(rest, NULL, 10) > 8192) { puts("IR_ERROR SIZE"); continue; }
            static char raw_rest[131072];
            if (strlen(rest) >= sizeof(raw_rest)) { puts("IR_ERROR SIZE"); continue; }
            strcpy(raw_rest, rest);
            char *parts[16384];
            size_t count = 0;
            char *save = NULL;
            for (char *part = strtok_r(rest, " \t\r\n", &save); part != NULL; part = strtok_r(NULL, " \t\r\n", &save)) parts[count++] = part;
            static char ir_buffer[32768], packet1[1024], packet2[1024], output1[262144], output2[262144];
            char *ir;
            if (line[0] == '4') {
                size_t ir_count = (size_t)strtoull(parts[0], NULL, 10);
                size_t ir_start = ir_count == 0 ? 0 : (size_t)(parts[1] - rest);
                size_t ir_end = ir_count == 0 ? 0 : (size_t)(parts[ir_count] - rest) + strlen(parts[ir_count]);
                if (ir_count > 8192 || ir_end - ir_start > 16384) { puts("IR_ERROR SIZE"); continue; }
                memcpy(ir_buffer, raw_rest + ir_start, ir_end - ir_start);
                ir_buffer[ir_end - ir_start] = 0;
                ir = ir_buffer;
                join_parts(parts, 1 + ir_count, count, packet1, sizeof(packet1));
            } else {
                size_t end = 2 + 5 * (size_t)strtoull(parts[0], NULL, 10);
                join_parts(parts, 0, end, ir_buffer, sizeof(ir_buffer));
                ir = compile_control(ir_buffer);
                if (strcmp(ir, "UNSUPPORTED") != 0) { strcpy(ir_buffer, ir); ir = ir_buffer; }
                size_t input_count = (size_t)strtoull(parts[end], NULL, 10);
                join_parts(parts, end, end + 1 + input_count, packet1, sizeof(packet1));
                if (line[0] == '5') join_parts(parts, end + 1 + input_count, count, packet2, sizeof(packet2));
            }
            if (strcmp(ir, "UNSUPPORTED") == 0) { puts(ir); continue; }
            strcpy(output1, control_run_ir(ir, packet1));
            if (strncmp(output1, "IR_ERROR ", 9) == 0 || strcmp(output1, "UNSUPPORTED") == 0) { puts(output1); continue; }
            if (line[0] == '5') {
                strcpy(output2, control_run_ir(ir, packet2));
                if (strncmp(output2, "IR_ERROR ", 9) == 0 || strcmp(output2, "UNSUPPORTED") == 0) { puts(output2); continue; }
            }
            char *ir_parts[8192];
            size_t ir_count = 0;
            for (char *part = strtok_r(ir, " \t\r\n", &save); part != NULL; part = strtok_r(NULL, " \t\r\n", &save)) ir_parts[ir_count++] = part;
            printf("IR");
            for (size_t index = 0; index < ir_count; index++) printf(" %lld", strtoll(ir_parts[index], NULL, 10));
            if (line[0] == '5') printf(" RUN1 %s RUN2 %s\n", output1, output2);
            else printf(" RUN %s\n", output1);
        }
    }
    free(line);
    return 0;
}
