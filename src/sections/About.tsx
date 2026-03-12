import { motion, useInView } from 'framer-motion';
import { useRef } from 'react';

export default function About() {
  const sectionRef = useRef(null);
  const isInView = useInView(sectionRef, { once: true, margin: '-100px' });

  return (
    <section
      id="about"
      ref={sectionRef}
      className="section-padding bg-[#faf9f5] relative overflow-hidden"
    >
      <div className="container-custom relative z-10">
        <div className="grid lg:grid-cols-2 gap-16 lg:gap-24 items-center">
          {/* Left Column - Image */}
          <motion.div
            initial={{ opacity: 0, x: -60 }}
            animate={isInView ? { opacity: 1, x: 0 } : {}}
            transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
            className="relative"
          >
            <div className="relative aspect-[4/3] rounded-2xl overflow-hidden">
              <img 
                src="/images/about-visual.jpg" 
                alt="Creative workspace" 
                className="w-full h-full object-cover"
              />
              {/* Gradient overlay with translucent red/blue */}
              <div className="absolute inset-0 bg-gradient-to-tr from-[#ff3b30]/10 via-transparent to-[#007aff]/10" />
            </div>
            
            {/* Floating accent orbs */}
            <div 
              className="absolute -bottom-6 -right-6 w-32 h-32 rounded-full"
              style={{
                background: 'radial-gradient(circle, rgba(255, 59, 48, 0.25) 0%, transparent 70%)',
              }}
            />
            <div 
              className="absolute -top-4 -left-4 w-24 h-24 rounded-full"
              style={{
                background: 'radial-gradient(circle, rgba(0, 122, 255, 0.2) 0%, transparent 70%)',
              }}
            />
          </motion.div>

          {/* Right Column - Content */}
          <div>
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={isInView ? { opacity: 1, y: 0 } : {}}
              transition={{ duration: 0.8, delay: 0.1, ease: [0.16, 1, 0.3, 1] }}
              className="flex items-center gap-4 mb-6"
            >
              <span className="w-8 h-[2px] bg-[#ff3b30]" />
              <span className="text-sm tracking-[0.2em] text-[#1a1a1a]/50 uppercase">
                About
              </span>
            </motion.div>

            <motion.h2
              initial={{ opacity: 0, y: 40 }}
              animate={isInView ? { opacity: 1, y: 0 } : {}}
              transition={{ duration: 0.8, delay: 0.2, ease: [0.16, 1, 0.3, 1] }}
              className="text-4xl md:text-5xl font-semibold text-[#1a1a1a] leading-[1.1] tracking-tight mb-8"
            >
              Building the future,
              <br />
              <span className="text-[#1a1a1a]/40">one ecosystem at a time</span>
            </motion.h2>

            <motion.div
              initial={{ opacity: 0, y: 40 }}
              animate={isInView ? { opacity: 1, y: 0 } : {}}
              transition={{ duration: 0.8, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
              className="space-y-4 text-[#1a1a1a]/70 leading-relaxed mb-8"
            >
              <p>
                I&apos;m Nuwanka — an entrepreneur, advisor, and writer.
              </p>
              <p>
                I work with startups, companies, and individuals to help them develop 
                their entire ecosystems A-Z. My focus areas are ideation, development, 
                management, and fundraising.
              </p>
              <p className="text-[#ff3b30] font-medium">
                Advisor &middot; Co-Founder &middot; Writer
              </p>
            </motion.div>

            {/* Stats with translucent backgrounds */}
            <motion.div
              initial={{ opacity: 0, y: 40 }}
              animate={isInView ? { opacity: 1, y: 0 } : {}}
              transition={{ duration: 0.8, delay: 0.4, ease: [0.16, 1, 0.3, 1] }}
              className="flex flex-wrap gap-4 pt-8 border-t border-[#1a1a1a]/10"
            >
              <div className="px-5 py-4 rounded-xl bg-[#ff3b30]/10">
                <div className="text-2xl font-semibold text-[#ff3b30]">50+</div>
                <div className="text-xs text-[#1a1a1a]/50">worked with 50+ companies</div>
              </div>
              <div className="px-5 py-4 rounded-xl bg-[#007aff]/10">
                <div className="text-2xl font-semibold text-[#007aff]">A-Z</div>
                <div className="text-xs text-[#1a1a1a]/50">Full Ecosystem</div>
              </div>
              <div className="px-5 py-4 rounded-xl bg-[#ffcc00]/10">
                <div className="text-2xl font-semibold text-[#d4a800]">4</div>
                <div className="text-xs text-[#1a1a1a]/50">Focus Areas</div>
              </div>
            </motion.div>
          </div>
        </div>
      </div>
    </section>
  );
}
