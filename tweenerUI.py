from maya import cmds

# "tweens" in Maya animation refer to a, auto-generated frame that exists between two key frames, 
# helping create smooth motion "in between"

# Maya uses interpolation curves to calculate tween values between keyframes
# Linear: constant speed
# Spline: smooth easing in and out

def tween(percentage, obj=None, attrs = None, selection = True):

    # if obj is not given, and selection it set to false, error early
    if not obj and not selection:
        raise ValueError("No object given to tween")
    
    # if no obj is specified, get it from the first selection
    if not obj:
        obj = cmds.ls(selection=True)[0]

    if not attrs:
        attrs = cmds.listAttr(obj, keyable=True)
    
    
    currentTime = cmds.currentTime(query=True)
    
    # Going through each attribute, and looking for the current and next keyframe
    # Examples of attributes: "translateX", "rotateY", etc.
    for attr in attrs:
        
        # Maya uses a dot notation for attributes, so we need to construct the full attribute name
        attrFull = "%s.%s" % (obj, attr)
        # Get the list of keyframes in the shot for the specific attribute
        keyframes = cmds.keyframe(attrFull, query = True)

        # If there are no keyframes for this attribute, skip it
        if not keyframes:
            #skips all code below and goes to next iteration of the for loop
            continue

        previousKeyframes = []
        for frame in keyframes:
            if frame < currentTime:
                previousKeyframes.append(frame)
        
        # for each keyframe, if the frame is after the current time, add it to laterKeyframes
        # python concept of list comprehension
        laterKeyframes = [frame for frame in keyframes if frame > currentTime]

        
        if not previousKeyframes and not laterKeyframes:
            continue

        if previousKeyframes:
            previousFrame = max(previousKeyframes) # closest of prev keyframes ot us (current time)
        else:
            previousFrame = None

        nextFrame = min(laterKeyframes) if laterKeyframes else None # closest of later keyframes to us (current time)
        
        if not previousFrame or not nextFrame:
            continue

        # Query the attribute at the given time (frame)
        previousValue = cmds.getAttr(attrFull, time=previousFrame)
        nextValue = cmds.getAttr(attrFull, time=nextFrame)

        difference = nextValue - previousValue
        # Gives amount we need to add to the previous value to get current value
        weightedDifference = difference * percentage / 100.0
        currentValue = previousValue + weightedDifference

        cmds.setKeyframe(attrFull, time=currentTime, value=currentValue)

class TweenWindow(object):

    windowName = "TweenerWindow"

    def show(self):
        if cmds.window(self.windowName, query=True, exists=True):
            cmds.deleteUI(self.windowName)
        cmds.window(self.windowName)


        self.buildUI()

        cmds.showWindow()

    def buildUI(self):

        column = cmds.columnLayout()
        cmds.text(label="Use this slider to set the tween amount")

        # anything after this will be in row layout
        row = cmds.rowLayout(numberOfColumns=2)
        self.slider = cmds.floatSlider(min = 0, max = 100, value = 50, step = 1, changeCommand=tween)
        cmds.button(label="Reset", command=self.reset)

        cmds.setParent(column)  # go back to the column layout
        cmds.button(label="Close", command = self.close)
        

    # anything not specified in the function is stores in *args
    # *args is a tuple of all the arguments passed to the function
    def reset(self, *args):
        cmds.floatSlider(self.slider, edit=True, value=50)

    def close(self, *args):
        cmds.deleteUI(self.windowName)