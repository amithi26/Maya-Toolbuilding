import argparse
import re
import os
import shutil

def main():
    parser = argparse.ArgumentParser(description="This is a batch renamer", usage="To replace all files with helo with goodbye insstead. python cliRenamer.py hello goodbye")
    parser.add_argument('instring', help="The word to replace")
    parser.add_argument('outstring', help="The word to replace it with")

    parser.add_argument('-d', help="--duplicate", help="Whether to duplicate or replace in spot", action = "store_true")
    parser.add_argument('-r', help="--regex", help="Whether the patterns are regex or not", action = "store_true")
    parser.add_argument('-o', help="--out", help="output location defaults to here", action = "store_true")

    args = parser.parse_args()
    rename(args.inString, args.outString, duplicate=args.duplicate, outDirectory=args.out, regex=args.regex)

def rename(inString, outString, duplicate=True, inDirectory=None, outDirectory=None, regex=False):
    if not inDirectory:
        inDirectory = os.getcwd()
    
    if not outDirectory:
        outDirectory = inDirectory

    outDirectory = os.path.abspath(outDirectory)

    if not os.path.exists(outDirectory):
        raise IOError("%s does not exist" % outDirectory)
    if not os.path.exists(inDirectory):
        raise IOError("%s does not exist" % inDirectory)

    for f in os.listdir(inDirectory):
        if f.startswith('.'):
            continue
        if regex:
            name = re.sub(inString, outString, f)
        else:
            name = f.replace(inString, outString)

        if name == f:
            continue
        src = os.path.join(inDirectory, f)    
        dest = os.path.join(outDirectory, name)

        if duplicate:
            shutil.copy2(src, dest)     
        else:
            os.rename(src, dest)  


if __name__ == '__main__':
    main()