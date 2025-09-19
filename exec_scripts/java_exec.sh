#!/bin/bash

# Find the Java file
JAVA_FILE=$(find /code/temp -name "*.java" | head -n 1)
if [ -z "$JAVA_FILE" ]; then
    echo "No Java file found" > /code/temp/compile_output.txt
    exit 1
fi

# Extract class name from file
CLASS_NAME=$(basename "$JAVA_FILE" .java)

# Compile with optimizations
javac -O -g:none "$JAVA_FILE" > /code/temp/compile_output.txt 2>&1
if [ $? -ne 0 ]; then
    exit 1
fi

# Run with optimized JVM settings
cd /code/temp
java -server -Xms32m -Xmx256m -XX:+UseParallelGC -XX:+OptimizeStringConcat -XX:+UseStringDeduplication "$CLASS_NAME" > /code/temp/output.txt 2>&1
exit $? 