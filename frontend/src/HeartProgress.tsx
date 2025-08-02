import { motion } from 'framer-motion'
import { Heart, Sparkles } from 'lucide-react'

interface HeartProgressProps {
  progress: number
  currentStep: string
  isLoading: boolean
}

export const HeartProgress = ({ progress, currentStep, isLoading }: HeartProgressProps) => {
  return (
    <div className="heart-progress-container">
      <div className="heart-progress-wrapper">
        {/* キラキラエフェクト */}
        <div className="sparkles-container">
          {[...Array(6)].map((_, i) => (
            <motion.div
              key={i}
              className="sparkle"
              style={{
                left: `${20 + i * 12}%`,
                top: `${15 + (i % 2) * 15}%`,
              }}
              animate={{
                scale: [0, 1, 0],
                rotate: [0, 180, 360],
                opacity: [0, 1, 0],
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                delay: i * 0.3,
                ease: "easeInOut",
              }}
            >
              <Sparkles className="w-4 h-4 text-yellow-400" />
            </motion.div>
          ))}
        </div>

        {/* メインロゴプログレス */}
        <div className="heart-main">
          {/* 背景ロゴ */}
          <div className="heart-background">
            <img 
              src="/emotigift-logo.jpg" 
              alt="EmotiGift Logo" 
              className="heart-base opacity-20 w-[100px] h-[100px] rounded-2xl object-cover"
            />
          </div>

          {/* プログレス用のロゴ */}
          <motion.div 
            className="heart-progress"
            style={{
              clipPath: `inset(${100 - progress}% 0 0 0)`,
            }}
            animate={{
              scale: isLoading ? [1, 1.05, 1] : 1,
            }}
            transition={{
              duration: 1.5,
              repeat: isLoading ? Infinity : 0,
              ease: "easeInOut",
            }}
          >
            <img 
              src="/emotigift-logo.jpg" 
              alt="EmotiGift Logo Progress" 
              className="heart-fill w-[100px] h-[100px] rounded-2xl object-cover"
            />
          </motion.div>

          {/* プログレス数値 */}
          <div className="progress-percentage">
            <motion.span
              animate={{
                opacity: [0.8, 1, 0.8],
              }}
              transition={{
                duration: 1.5,
                repeat: Infinity,
                ease: "easeInOut",
              }}
            >
              {Math.round(progress)}%
            </motion.span>
          </div>
        </div>

        {/* ステップテキスト */}
        <motion.p 
          className="progress-step-text"
          animate={{
            opacity: [0.7, 1, 0.7],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        >
          {currentStep}
        </motion.p>

        {/* 浮遊ハートエフェクト */}
        {isLoading && (
          <div className="floating-hearts">
            {[...Array(3)].map((_, i) => (
              <motion.div
                key={i}
                className="floating-heart"
                style={{
                  left: `${30 + i * 20}%`,
                }}
                animate={{
                  y: [-20, -60, -20],
                  opacity: [0, 1, 0],
                  scale: [0.5, 1, 0.5],
                }}
                transition={{
                  duration: 3,
                  repeat: Infinity,
                  delay: i * 0.8,
                  ease: "easeInOut",
                }}
              >
                <Heart className="w-6 h-6 text-pink-400 fill-pink-400" />
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}