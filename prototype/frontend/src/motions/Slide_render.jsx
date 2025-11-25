import React from 'react'
import { motion as Motion } from 'framer-motion' // motion has framer-motion in it

const Slide_render = ({children,direction='left',delay=0.15}) => {
//  slide from different directions , based on the children prop
    const InitialPosition = (dir)=>{
        switch(dir){
            case 'right':
                return {x:50,opacity:0};
            case 'left':
                return {x:-50,opacity:0};
            case 'up':
                return {y:70,opacity:0};
            case 'down':
                return {y:-70,opacity:0};
        }
    }

    // final state
    const animateState ={
        x:0,
        y:0,
        opacity:1
    };
    // transition property
    const transition = {
        duration:0.5,
        delay:delay,
        ease: "easeInOut"
    };

  return (
    <Motion.div
        initial={InitialPosition(direction)}
        animate={animateState}
        transition={transition}
    >
        {children}
    </Motion.div>
  )
}

export  {Slide_render};
