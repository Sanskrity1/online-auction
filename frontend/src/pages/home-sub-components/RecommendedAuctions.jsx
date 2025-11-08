import React, { useEffect, useState } from "react";
import { useSelector } from "react-redux";
import axios from "axios";
import Card from "@/custom-components/Card";

const RecommendedAuctions = () => {
  const { user, isAuthenticated } = useSelector((state) => state.user);
  const [recommendations, setRecommendations] = useState([]);

  useEffect(() => {
    if (!isAuthenticated || !user?._id) return;

    axios
      .get(`http://127.0.0.1:5000/recommend/${user._id}`)
      .then((res) => {
        setRecommendations(res.data);
      })
      .catch((err) => console.log("Recommendation Error:", err));
  }, [isAuthenticated, user]);

  if (!isAuthenticated || recommendations.length === 0) return null;

  return (
    <section className="my-8">
      <h3 className="text-[#111] text-xl font-semibold mb-2 min-[480px]:text-xl md:text-2xl lg:text-3xl">
        Recommended For You
      </h3>
      <div className="flex flex-wrap gap-6">
        {recommendations.map((element) => (
          <Card
            key={element._id}
            id={element._id}
            title={element.title}
            imgSrc={element.image?.url}
            startTime={element.startTime}
            endTime={element.endTime}
            startingBid={element.startingPrice || element.startingBid}
          />
        ))}
      </div>
    </section>
  );
};

export default RecommendedAuctions;
