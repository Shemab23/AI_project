import React from 'react'
import { motion as Motion  } from 'framer-motion' // motion has framer-motion in it


export const Button_motion = ({children,delay=0,scale=1,className='',onClick}) => {

  const transition = {
    duration:0.3,
    delay:delay,
    ease: "easeInOut"
  };
  const initialScale = scale;
  const whileHoverScale = initialScale + 0.05;
  const whileTapScale = initialScale - 0.04;
  // increase scale a bit on hover, decrease a bit on tap
  return (
    <Motion.div
      initial={{ scale: initialScale }}
      whileHover={{
        scale: whileHoverScale,
        originX: -0.15,
        originY: 0.15,
      }}
      whileTap={{
        scale: whileTapScale,
        originX: 0.2,
        originY: 0.5,

      }}
      transition={transition}
      className={`inline-block cursor-pointer ${className}`}
      onClick={onClick}
    >
      {children}
    </Motion.div>
  )
}
