#!/bin/sh
# portable.sh - POSIX shell compatible with macOS
# Prints the number of arguments

# $0 is the script name, $# is the number of arguments
# We want to print the number of arguments passed to the script
# In POSIX sh, $# gives the number of positional parameters (arguments)

echo "$#"
