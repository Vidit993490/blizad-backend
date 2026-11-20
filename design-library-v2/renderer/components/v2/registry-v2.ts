// design-library-v2 · merge into src/components/sections/registry.ts:  export const registry = { ...v1, ...registryV2 }
import { NavSplitCenter, NavBrutal, NavMasthead, NavRail, NavTicker, NavSegmented, NavUtility, NavIndex } from "./nav";
import {
  HeroEditorialCover, HeroBrutalPoster, HeroSoftCentered, HeroArch, HeroFullBleed, HeroCollage, HeroFramedPrint,
  HeroColorSplit, HeroBento, HeroMagazine, HeroWindow, HeroStackedOutline,
} from "./hero";
import {
  ServicesIndexTable, ServicesChipCards, ServicesIconRows, ServicesStickerGrid, ServicesImageCards, WorkMasonry, WorkPolaroids,
  ManifestoDropCap, ManifestoOrnament, AboutOverlap, StatsBlocks, StatsLedger, TestimonialNotes, TestimonialEditorial,
  ProcessConnected, ProcessReceipt, FaqColumns, CtaPostcard, CtaSplitBlock, CtaStamp, GalleryFilmstrip, GalleryMosaic,
  LogosWordWall, MenuBoard, TeamRows, ContactCard,
} from "./body";
import { FooterBroadsheet, FooterBlocks, FooterBigContact, FooterCurtain, FooterCards, FooterSignature } from "./footer";

export const registryV2 = {
  "NAV-09": NavSplitCenter, "NAV-10": NavBrutal, "NAV-11": NavMasthead, "NAV-12": NavRail,
  "NAV-13": NavTicker, "NAV-14": NavSegmented, "NAV-15": NavUtility, "NAV-16": NavIndex,
  "HERO-11": HeroEditorialCover, "HERO-12": HeroBrutalPoster, "HERO-13": HeroSoftCentered, "HERO-14": HeroArch,
  "HERO-15": HeroFullBleed, "HERO-16": HeroCollage, "HERO-17": HeroFramedPrint, "HERO-18": HeroColorSplit,
  "HERO-19": HeroBento, "HERO-20": HeroMagazine, "HERO-21": HeroWindow, "HERO-22": HeroStackedOutline,
  "SERVICES-05": ServicesIndexTable, "SERVICES-06": ServicesChipCards, "SERVICES-07": ServicesIconRows,
  "SERVICES-08": ServicesStickerGrid, "SERVICES-09": ServicesImageCards,
  "WORK-05": WorkMasonry, "WORK-06": WorkPolaroids,
  "ABOUT-03": ManifestoDropCap, "ABOUT-04": ManifestoOrnament, "ABOUT-05": AboutOverlap,
  "STATS-03": StatsBlocks, "STATS-04": StatsLedger,
  "TESTI-03": TestimonialNotes, "TESTI-04": TestimonialEditorial,
  "PROCESS-03": ProcessConnected, "PROCESS-04": ProcessReceipt,
  "FAQ-02": FaqColumns,
  "CTA-04": CtaPostcard, "CTA-05": CtaSplitBlock, "CTA-06": CtaStamp,
  "GALLERY-02": GalleryFilmstrip, "GALLERY-03": GalleryMosaic,
  "LOGOS-03": LogosWordWall, "PRICELIST-02": MenuBoard, "TEAM-02": TeamRows, "CONTACT-03": ContactCard,
  "FOOTER-06": FooterBroadsheet, "FOOTER-07": FooterBlocks, "FOOTER-08": FooterBigContact,
  "FOOTER-09": FooterCurtain, "FOOTER-10": FooterCards, "FOOTER-11": FooterSignature,
} as const;
