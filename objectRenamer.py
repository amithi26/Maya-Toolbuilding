from maya import cmds

SUFFIXES = {
    "mesh": "geo",
    "joint": "jnt",
    "camera": None,
    "ambientLight": "lgt"
}

DEFAULT_SUFFIX = "grp"

def rename(selection = False):
    """"Docstring for rename
    This function will rename any object to have the correct suffix
    :param selection: Description
    :type selection: whether or not we use current selection
    :return: list of any objects we operated on
    :rtype: Any"""
    print("RENAME FUNCTION")
    objects = cmds.ls(selection=selection, dag=True, long=True)
    
    if selection and not objects:
        raise RuntimeError("Nothing selected!")

    objects.sort(key=len, reverse=True)

    for obj in objects:
        shortName = obj.split("|")[-1]
        children = cmds.listRelatives(obj, children=True, fullPath=True) or []
        if len(children) == 1:
            child = children[0]
            objType = cmds.objectType(child)
        else:
            objType = cmds.objectType(obj)    
        
        suffix = SUFFIXES.get(objType, DEFAULT_SUFFIX)
        if not suffix:
            continue

        if obj.endswith('_' + suffix):
            continue
        newName = "%s_%s" % (shortName, suffix)
        cmds.rename(obj, newName)

        index = objects.index(obj)
        objects[index] = obj.replace(shortName, newName)
    return objects
        
